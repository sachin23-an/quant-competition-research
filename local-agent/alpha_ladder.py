import argparse
import csv
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

from brain_miner import BASE_DIR, RUNS_CSV, authenticate_brain, log_result, simulate_one

OUTPUT_MD = BASE_DIR / "alpha_ladders.md"


def build_pnc_for_e5npggyp() -> list[dict[str, Any]]:
    """50 PnC variations for E5NpGGYP (30d Call IV + 3d Price Reversal)."""
    iv = "ts_backfill(implied_volatility_call_30, 15)"
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str, cap_grp: bool = False) -> None:
        grp = 'bucket(rank(cap), range="0.1,1,0.2")' if cap_grp else neut.lower()
        expr = f"scale(winsorize(group_neutralize({sig}, {grp}), std=2.5))"
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": "E5NpGGYP",
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"E5NpGGYP PnC: {note} ({neut}, D={decay})",
            })

    # 1. ts_delay dials across Neut/Decay/Reversal lookbacks (18 specs)
    for dly, rev_d, rev_z, neut, decay, trunc in [
        (1, 3, 10, "SUBINDUSTRY", 40, 0.05),
        (2, 3, 10, "SUBINDUSTRY", 40, 0.05),
        (4, 3, 10, "SUBINDUSTRY", 40, 0.06),
        (7, 3, 10, "SUBINDUSTRY", 45, 0.06),
        (12, 3, 10, "SUBINDUSTRY", 45, 0.06),
        (20, 3, 10, "SUBINDUSTRY", 45, 0.06),
        (1, 3, 10, "INDUSTRY", 35, 0.05),
        (3, 3, 10, "INDUSTRY", 40, 0.06),
        (6, 3, 10, "INDUSTRY", 40, 0.06),
        (10, 3, 10, "INDUSTRY", 45, 0.06),
        (15, 3, 10, "INDUSTRY", 45, 0.06),
        (2, 3, 10, "MARKET", 35, 0.05),
        (5, 3, 10, "MARKET", 40, 0.06),
        (10, 3, 10, "MARKET", 45, 0.06),
        (3, 5, 15, "SUBINDUSTRY", 35, 0.06),
        (5, 5, 15, "INDUSTRY", 35, 0.06),
        (8, 5, 20, "INDUSTRY", 30, 0.06),
        (4, 1, 5, "SUBINDUSTRY", 45, 0.05),
    ]:
        sig = f"group_rank(ts_zscore(ts_delay({iv}, {dly}), 20), {neut.lower()}) + rank(ts_zscore(-ts_delta(close, {rev_d}), {rev_z}))"
        add(sig, neut, decay, trunc, f"delay k={dly}, rev={rev_d}/{rev_z}")

    # 2. ts_mean smoothing dials (like 58A8JPe6!) (14 specs)
    for win, rev_d, neut, decay in [
        (10, 3, "SUBINDUSTRY", 35),
        (20, 3, "SUBINDUSTRY", 35),
        (40, 3, "SUBINDUSTRY", 35),
        (80, 3, "SUBINDUSTRY", 35),
        (120, 3, "SUBINDUSTRY", 30),
        (180, 3, "SUBINDUSTRY", 30),
        (20, 3, "INDUSTRY", 35),
        (40, 3, "INDUSTRY", 30),
        (60, 3, "INDUSTRY", 30),
        (120, 3, "INDUSTRY", 25),
        (20, 3, "MARKET", 30),
        (40, 3, "MARKET", 30),
        (80, 3, "MARKET", 25),
        (60, 5, "SUBINDUSTRY", 25),
    ]:
        sig = f"group_rank(ts_mean({iv}, {win}), {neut.lower()}) + rank(ts_zscore(-ts_delta(close, {rev_d}), 10))"
        add(sig, neut, decay, 0.06, f"ts_mean({win}) rev={rev_d}")

    # 3. Structural un-ranked zscore, signed_power, ts_decay_linear, weights, rank(), cap_group (18 specs)
    for iv_z, rev_d, rev_z, neut, decay, trunc, mode in [
        (20, 3, 10, "SUBINDUSTRY", 40, 0.06, "zscore_sum"),
        (20, 3, 10, "INDUSTRY", 35, 0.06, "zscore_sum"),
        (20, 3, 10, "MARKET", 35, 0.06, "zscore_sum"),
        (40, 3, 10, "SUBINDUSTRY", 35, 0.06, "zscore_sum"),
        (60, 5, 20, "INDUSTRY", 30, 0.07, "zscore_sum"),
        (20, 3, 10, "SUBINDUSTRY", 40, 0.06, "pwr13"),
        (20, 3, 10, "INDUSTRY", 35, 0.06, "pwr13"),
        (20, 3, 10, "SUBINDUSTRY", 40, 0.06, "pwr05"),
        (20, 3, 10, "INDUSTRY", 35, 0.06, "pwr05"),
        (20, 3, 10, "SUBINDUSTRY", 25, 0.06, "dual_decay"),
        (20, 3, 10, "INDUSTRY", 25, 0.06, "dual_decay"),
        (40, 5, 10, "SUBINDUSTRY", 20, 0.06, "dual_decay"),
        (20, 3, 10, "SUBINDUSTRY", 40, 0.06, "w70_30"),
        (20, 3, 10, "SUBINDUSTRY", 40, 0.06, "w30_70"),
        (20, 3, 10, "INDUSTRY", 40, 0.06, "w70_30"),
        (20, 3, 10, "INDUSTRY", 35, 0.06, "rank_sum"),
        (40, 3, 10, "SUBINDUSTRY", 35, 0.06, "rank_sum"),
        (20, 3, 10, "SECTOR", 40, 0.06, "grp_rank"),
    ]:
        iv_term = f"ts_zscore({iv}, {iv_z})"
        rev_term = f"ts_zscore(-ts_delta(close, {rev_d}), {rev_z})"
        if mode == "zscore_sum":
            sig = f"{iv_term} + {rev_term}"
        elif mode == "pwr13":
            sig = f"signed_power({iv_term}, 1.3) + {rev_term}"
        elif mode == "pwr05":
            sig = f"signed_power({iv_term}, 0.5) + signed_power({rev_term}, 0.5)"
        elif mode == "dual_decay":
            sig = f"group_rank(ts_decay_linear({iv_term}, 15), {neut.lower()}) + rank(ts_decay_linear({rev_term}, 8))"
        elif mode == "w70_30":
            sig = f"0.7 * group_rank({iv_term}, {neut.lower()}) + 0.3 * rank({rev_term})"
        elif mode == "w30_70":
            sig = f"0.3 * group_rank({iv_term}, {neut.lower()}) + 0.7 * rank({rev_term})"
        elif mode == "rank_sum":
            sig = f"rank({iv_term}) + rank({rev_term})"
        else:
            sig = f"group_rank({iv_term}, sector) + rank({rev_term})"
        add(sig, neut, decay, trunc, f"{mode} iv={iv_z} rev={rev_d}")

    return specs[:50]


def build_pnc_for_mldmeln5() -> list[dict[str, Any]]:
    """50 PnC variations for mLdmelN5 (operating_income / assets ROA + 3d Price Reversal)."""
    roa = "operating_income / assets"
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str) -> None:
        expr = f"scale(winsorize(group_neutralize({sig}, {neut.lower()}), std=2.5))"
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": "mLdmelN5",
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"mLdmelN5 PnC: {note} ({neut}, D={decay})",
            })

    # 1. ts_delay dials across Neut/Decay/Reversal (18 specs)
    for dly, rev_d, rev_z, neut, decay, trunc in [
        (1, 3, 10, "INDUSTRY", 30, 0.04),
        (3, 3, 10, "INDUSTRY", 30, 0.05),
        (5, 3, 10, "INDUSTRY", 35, 0.05),
        (10, 3, 10, "INDUSTRY", 35, 0.06),
        (15, 3, 10, "INDUSTRY", 40, 0.06),
        (25, 3, 10, "INDUSTRY", 40, 0.06),
        (2, 3, 10, "SUBINDUSTRY", 35, 0.05),
        (5, 3, 10, "SUBINDUSTRY", 40, 0.06),
        (10, 3, 10, "SUBINDUSTRY", 40, 0.06),
        (2, 3, 10, "MARKET", 35, 0.05),
        (5, 3, 10, "MARKET", 40, 0.06),
        (10, 3, 10, "MARKET", 45, 0.06),
        (20, 3, 10, "MARKET", 45, 0.06),
        (3, 5, 15, "INDUSTRY", 30, 0.05),
        (7, 5, 15, "INDUSTRY", 35, 0.06),
        (5, 5, 20, "MARKET", 35, 0.06),
        (4, 1, 5, "INDUSTRY", 35, 0.05),
        (8, 3, 10, "SECTOR", 35, 0.06),
    ]:
        sig = f"rank(ts_zscore(ts_delay({roa}, {dly}), 60)) + rank(ts_zscore(-ts_delta(close, {rev_d}), {rev_z}))"
        add(sig, neut, decay, trunc, f"delay k={dly} rev={rev_d}/{rev_z}")

    # 2. ts_mean smoothing dials (14 specs)
    for win, rev_d, neut, decay in [
        (20, 3, "INDUSTRY", 25),
        (40, 3, "INDUSTRY", 25),
        (80, 3, "INDUSTRY", 25),
        (120, 3, "INDUSTRY", 25),
        (180, 3, "INDUSTRY", 30),
        (240, 3, "INDUSTRY", 30),
        (40, 3, "SUBINDUSTRY", 30),
        (80, 3, "SUBINDUSTRY", 30),
        (120, 3, "SUBINDUSTRY", 30),
        (40, 3, "MARKET", 30),
        (80, 3, "MARKET", 30),
        (120, 3, "MARKET", 30),
        (60, 5, "INDUSTRY", 25),
        (120, 5, "MARKET", 30),
    ]:
        sig = f"rank(ts_mean({roa}, {win})) + rank(ts_zscore(-ts_delta(close, {rev_d}), 10))"
        add(sig, neut, decay, 0.06, f"ts_mean({win}) rev={rev_d}")

    # 3. Structural variations: un-ranked zscore, signed_power, group_rank, dual_decay, blends (18 specs)
    for roa_z, rev_d, rev_z, neut, decay, trunc, mode in [
        (60, 3, 10, "INDUSTRY", 25, 0.06, "zscore_sum"),
        (60, 3, 10, "MARKET", 30, 0.06, "zscore_sum"),
        (60, 3, 10, "SUBINDUSTRY", 30, 0.06, "zscore_sum"),
        (120, 5, 15, "INDUSTRY", 30, 0.06, "zscore_sum"),
        (60, 3, 10, "INDUSTRY", 25, 0.06, "pwr13"),
        (60, 3, 10, "MARKET", 30, 0.06, "pwr13"),
        (60, 3, 10, "INDUSTRY", 25, 0.06, "pwr05"),
        (60, 3, 10, "INDUSTRY", 20, 0.05, "grp_rank"),
        (60, 3, 10, "SUBINDUSTRY", 25, 0.05, "grp_rank"),
        (120, 3, 10, "INDUSTRY", 20, 0.06, "grp_rank"),
        (60, 3, 10, "INDUSTRY", 15, 0.05, "dual_decay"),
        (60, 3, 10, "MARKET", 15, 0.05, "dual_decay"),
        (60, 3, 10, "SUBINDUSTRY", 20, 0.05, "dual_decay"),
        (60, 3, 10, "INDUSTRY", 25, 0.06, "w70_30"),
        (60, 3, 10, "INDUSTRY", 25, 0.06, "w30_70"),
        (60, 3, 10, "MARKET", 30, 0.06, "w70_30"),
        (60, 3, 10, "MARKET", 30, 0.06, "w30_70"),
        (60, 3, 10, "SECTOR", 35, 0.06, "rank_sum"),
    ]:
        roa_term = f"ts_zscore({roa}, {roa_z})"
        rev_term = f"ts_zscore(-ts_delta(close, {rev_d}), {rev_z})"
        if mode == "zscore_sum":
            sig = f"{roa_term} + {rev_term}"
        elif mode == "pwr13":
            sig = f"signed_power({roa_term}, 1.3) + {rev_term}"
        elif mode == "pwr05":
            sig = f"signed_power({roa_term}, 0.5) + signed_power({rev_term}, 0.5)"
        elif mode == "grp_rank":
            sig = f"group_rank({roa_term}, {neut.lower()}) + rank({rev_term})"
        elif mode == "dual_decay":
            sig = f"rank(ts_decay_linear({roa_term}, 20)) + rank(ts_decay_linear({rev_term}, 8))"
        elif mode == "w70_30":
            sig = f"0.7 * rank({roa_term}) + 0.3 * rank({rev_term})"
        elif mode == "w30_70":
            sig = f"0.3 * rank({roa_term}) + 0.7 * rank({rev_term})"
        else:
            sig = f"rank({roa_term}) + rank({rev_term})"
        add(sig, neut, decay, trunc, f"{mode} roa={roa_z} rev={rev_d}")

    return specs[:50]


def build_pnc_for_rk0eoel8() -> list[dict[str, Any]]:
    """50 PnC variations for rK0eoEL8 (News + Price Regime Switcher)."""
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(expr: str, neut: str, decay: int, trunc: float, note: str) -> None:
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": "rK0eoEL8",
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"rK0eoEL8 PnC: {note} ({neut}, D={decay})",
            })

    for thresh in (0.4, 0.5, 0.6, 0.7, 0.8):
        for sum_w in (20, 40, 60, 80):
            for neut, decay in [("SUBINDUSTRY", 10), ("INDUSTRY", 15)]:
                add(
                    f"rank(ts_sum(vec_avg(nws12_afterhsz_sl), {sum_w})) > {thresh} ? 1 : rank(-ts_delta(vwap, 3))",
                    neut, decay, 0.05, f"w={sum_w} th={thresh}",
                )
    for dly in (1, 2, 4, 7, 10):
        for neut, decay in [("SUBINDUSTRY", 12), ("INDUSTRY", 15), ("MARKET", 15)]:
            add(
                f"rank(ts_delay(ts_sum(vec_avg(nws12_afterhsz_sl), 40), {dly})) > 0.6 ? 1 : rank(-ts_delta(vwap, 3))",
                neut, decay, 0.05, f"delay={dly}",
            )
    for rev_d in (2, 5, 8, 10):
        for neut, decay in [("SUBINDUSTRY", 10), ("INDUSTRY", 15), ("MARKET", 15)]:
            add(
                f"rank(ts_sum(vec_avg(nws12_afterhsz_sl), 40)) > 0.6 ? 1 : rank(-ts_delta(vwap, {rev_d}))",
                neut, decay, 0.05, f"vwap_delta={rev_d}",
            )
    return specs[:50]


def build_pnc_generic_two_leg(target: str, core: str, core_z: int = 20) -> list[dict[str, Any]]:
    """Generate 75 clean PnC variations for any two-leg (core + short-term reversal) expression."""
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str) -> None:
        expr = f"scale(winsorize(group_neutralize({sig}, {neut.lower()}), std=2.5))"
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": target,
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"{target} PnC: {note} ({neut}, D={decay})",
            })

    # 1. Delay + Neutralization + Decay sweeps (18)
    for dly, rev_d, neut, decay, trunc in [
        (0, 3, "INDUSTRY", 20, 0.05),
        (1, 3, "INDUSTRY", 25, 0.05),
        (2, 3, "INDUSTRY", 25, 0.06),
        (4, 3, "INDUSTRY", 30, 0.06),
        (7, 3, "INDUSTRY", 35, 0.06),
        (12, 3, "INDUSTRY", 35, 0.06),
        (0, 3, "SUBINDUSTRY", 25, 0.05),
        (1, 3, "SUBINDUSTRY", 30, 0.06),
        (3, 3, "SUBINDUSTRY", 35, 0.06),
        (7, 3, "SUBINDUSTRY", 40, 0.06),
        (0, 3, "MARKET", 25, 0.05),
        (2, 3, "MARKET", 30, 0.06),
        (5, 3, "MARKET", 35, 0.06),
        (10, 3, "MARKET", 40, 0.06),
        (3, 5, "INDUSTRY", 25, 0.06),
        (5, 5, "SUBINDUSTRY", 30, 0.06),
        (2, 5, "MARKET", 30, 0.06),
        (4, 3, "SECTOR", 35, 0.06),
    ]:
        inner_core = f"ts_delay({core}, {dly})" if dly > 0 else core
        sig = f"rank(ts_zscore({inner_core}, {core_z})) + rank(ts_zscore(-ts_delta(close, {rev_d}), 10))"
        add(sig, neut, decay, trunc, f"delay={dly} rev={rev_d}")

    # 2. ts_mean smoothing dials (14)
    for win, neut, decay in [
        (15, "INDUSTRY", 25), (30, "INDUSTRY", 25), (60, "INDUSTRY", 25), (120, "INDUSTRY", 25),
        (20, "SUBINDUSTRY", 30), (40, "SUBINDUSTRY", 30), (80, "SUBINDUSTRY", 30), (120, "SUBINDUSTRY", 25),
        (20, "MARKET", 25), (60, "MARKET", 25), (120, "MARKET", 25),
        (40, "SECTOR", 30), (80, "SECTOR", 30), (180, "INDUSTRY", 30),
    ]:
        sig = f"rank(ts_mean({core}, {win})) + rank(ts_zscore(-ts_delta(close, 3), 10))"
        add(sig, neut, decay, 0.06, f"ts_mean({win})")

    # 3. Structural champion transforms: w30_70, w70_30, zscore_sum, signed_power(0.5/1.3), group_rank, dual_decay (18)
    c_term = f"ts_zscore({core}, {core_z})"
    r_term = "ts_zscore(-ts_delta(close, 3), 10)"
    for neut, decay, trunc, mode in [
        ("INDUSTRY", 25, 0.06, "w30_70"), ("SUBINDUSTRY", 30, 0.06, "w30_70"), ("MARKET", 25, 0.06, "w30_70"),
        ("INDUSTRY", 25, 0.06, "w20_80"), ("SUBINDUSTRY", 30, 0.06, "w20_80"),
        ("INDUSTRY", 25, 0.06, "w70_30"), ("SUBINDUSTRY", 30, 0.06, "w70_30"),
        ("INDUSTRY", 25, 0.06, "pwr05"), ("SUBINDUSTRY", 30, 0.06, "pwr05"), ("MARKET", 25, 0.06, "pwr05"),
        ("INDUSTRY", 25, 0.06, "pwr13"), ("SUBINDUSTRY", 30, 0.06, "pwr13"),
        ("INDUSTRY", 25, 0.06, "zscore_sum"), ("SUBINDUSTRY", 30, 0.06, "zscore_sum"),
        ("INDUSTRY", 25, 0.06, "grp_rank"), ("SUBINDUSTRY", 30, 0.06, "grp_rank"),
        ("INDUSTRY", 20, 0.06, "dual_decay"), ("SUBINDUSTRY", 25, 0.06, "dual_decay"),
    ]:
        if mode == "w30_70":
            sig = f"0.3 * group_rank({c_term}, {neut.lower()}) + 0.7 * rank({r_term})"
        elif mode == "w20_80":
            sig = f"0.2 * group_rank({c_term}, {neut.lower()}) + 0.8 * rank({r_term})"
        elif mode == "w70_30":
            sig = f"0.7 * group_rank({c_term}, {neut.lower()}) + 0.3 * rank({r_term})"
        elif mode == "pwr05":
            sig = f"signed_power({c_term}, 0.5) + signed_power({r_term}, 0.5)"
        elif mode == "pwr13":
            sig = f"signed_power({c_term}, 1.3) + {r_term}"
        elif mode == "zscore_sum":
            sig = f"{c_term} + {r_term}"
        elif mode == "grp_rank":
            sig = f"group_rank({c_term}, {neut.lower()}) + rank({r_term})"
        else:
            sig = f"rank(ts_decay_linear({c_term}, 15)) + rank(ts_decay_linear({r_term}, 8))"
        add(sig, neut, decay, trunc, mode)

    # 4. Extra 25 high-signal variations for --per-target 75 (weights, ts_rank, horizons, trunc/decay dials)
    for neut, decay, trunc, mode in [
        ("INDUSTRY", 25, 0.05, "w15_85"), ("SUBINDUSTRY", 30, 0.05, "w15_85"),
        ("INDUSTRY", 25, 0.06, "w25_75"), ("SUBINDUSTRY", 30, 0.06, "w25_75"),
        ("INDUSTRY", 25, 0.06, "w40_60"), ("SUBINDUSTRY", 30, 0.06, "w40_60"),
        ("MARKET", 30, 0.06, "w40_60"), ("SECTOR", 30, 0.06, "w40_60"),
        ("INDUSTRY", 25, 0.06, "w60_40"), ("SUBINDUSTRY", 30, 0.06, "w60_40"),
        ("MARKET", 30, 0.06, "w60_40"), ("INDUSTRY", 25, 0.06, "w80_20"),
        ("INDUSTRY", 20, 0.05, "ts_rank_sum"), ("SUBINDUSTRY", 25, 0.05, "ts_rank_sum"),
        ("MARKET", 25, 0.05, "ts_rank_sum"), ("SECTOR", 30, 0.06, "ts_rank_sum"),
        ("INDUSTRY", 15, 0.04, "rev2"), ("SUBINDUSTRY", 20, 0.04, "rev2"),
        ("INDUSTRY", 35, 0.07, "rev4"), ("SUBINDUSTRY", 40, 0.07, "rev4"),
        ("MARKET", 35, 0.07, "rev6"), ("INDUSTRY", 45, 0.05, "rev1"),
        ("SECTOR", 30, 0.06, "pwr05"), ("SECTOR", 30, 0.06, "grp_rank"),
        ("MARKET", 20, 0.05, "dual_decay"),
    ]:
        if mode == "w15_85":
            sig = f"0.15 * group_rank({c_term}, {neut.lower()}) + 0.85 * rank({r_term})"
        elif mode == "w25_75":
            sig = f"0.25 * group_rank({c_term}, {neut.lower()}) + 0.75 * rank({r_term})"
        elif mode == "w40_60":
            sig = f"0.4 * group_rank({c_term}, {neut.lower()}) + 0.6 * rank({r_term})"
        elif mode == "w60_40":
            sig = f"0.6 * group_rank({c_term}, {neut.lower()}) + 0.4 * rank({r_term})"
        elif mode == "w80_20":
            sig = f"0.8 * group_rank({c_term}, {neut.lower()}) + 0.2 * rank({r_term})"
        elif mode == "ts_rank_sum":
            sig = f"ts_rank({core}, {core_z}) + ts_rank(-ts_delta(close, 3), 10)"
        elif mode == "rev1":
            sig = f"rank({c_term}) + rank(ts_zscore(-ts_delta(close, 1), 10))"
        elif mode == "rev2":
            sig = f"rank({c_term}) + rank(ts_zscore(-ts_delta(close, 2), 10))"
        elif mode == "rev4":
            sig = f"rank({c_term}) + rank(ts_zscore(-ts_delta(close, 4), 10))"
        elif mode == "rev6":
            sig = f"rank({c_term}) + rank(ts_zscore(-ts_delta(close, 6), 15))"
        elif mode == "pwr05":
            sig = f"signed_power({c_term}, 0.5) + signed_power({r_term}, 0.5)"
        elif mode == "grp_rank":
            sig = f"group_rank({c_term}, {neut.lower()}) + rank({r_term})"
        else:
            sig = f"rank(ts_decay_linear({c_term}, 15)) + rank(ts_decay_linear({r_term}, 8))"
        add(sig, neut, decay, trunc, mode)
    return specs[:75]


def build_pnc_iv60_cap() -> list[dict[str, Any]]:
    """60d IV Skew using cap_group (fixes SubUniv=FAIL that blocked 2.02 Sharpe xA26NW8g)."""
    raw = "ts_backfill(implied_volatility_call_60 - implied_volatility_put_60, 15)"
    cap = 'bucket(rank(cap), range="0.1,1,0.2")'
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(inner: str, neut: str, decay: int, trunc: float, note: str) -> None:
        expr = f"iv_skew = {inner}; cap_group = {cap}; sig = group_neutralize(iv_skew, cap_group); scale(winsorize(sig, std=2.5))"
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": "ZYX131Zx_cap",
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"ZYX131Zx_cap PnC: {note} ({neut}, D={decay})",
            })

    for win, neut, decay, trunc in [
        (40, "INDUSTRY", 20, 0.06), (60, "INDUSTRY", 25, 0.06), (80, "INDUSTRY", 20, 0.07),
        (120, "INDUSTRY", 25, 0.07), (180, "INDUSTRY", 25, 0.07), (240, "INDUSTRY", 25, 0.07),
        (60, "SUBINDUSTRY", 25, 0.06), (80, "SUBINDUSTRY", 25, 0.07), (120, "SUBINDUSTRY", 25, 0.07),
        (60, "MARKET", 20, 0.06), (120, "MARKET", 20, 0.07), (120, "SECTOR", 25, 0.07),
    ]:
        add(f"ts_mean({raw}, {win})", neut, decay, trunc, f"ts_mean({win})")

    for dly, neut, decay, trunc in [
        (0, "INDUSTRY", 20, 0.07), (1, "INDUSTRY", 20, 0.07), (3, "INDUSTRY", 20, 0.06),
        (5, "INDUSTRY", 25, 0.06), (10, "INDUSTRY", 25, 0.06), (15, "INDUSTRY", 30, 0.06),
        (2, "SUBINDUSTRY", 20, 0.06), (5, "SUBINDUSTRY", 25, 0.06), (10, "SUBINDUSTRY", 30, 0.06),
        (3, "MARKET", 15, 0.06), (7, "MARKET", 20, 0.06), (14, "MARKET", 25, 0.06),
    ]:
        inner = raw if dly == 0 else f"ts_delay({raw}, {dly})"
        add(inner, neut, decay, trunc, f"delay={dly}")

    for dly, neut, decay in [
        (0, "INDUSTRY", 20), (2, "INDUSTRY", 20), (5, "INDUSTRY", 25),
        (1, "SUBINDUSTRY", 20), (4, "SUBINDUSTRY", 25), (3, "MARKET", 20),
    ]:
        add(f"rank(ts_delay({raw}, {dly}))", neut, decay, 0.05, f"rank+delay={dly}")

    for w in (0.3, 0.5, 0.7):
        for neut, dec in [("INDUSTRY", 25), ("SUBINDUSTRY", 30), ("MARKET", 25)]:
            add(f"{w} * rank({raw}) + {round(1-w, 1)} * rank(-ts_delta(close, 3))", neut, dec, 0.05, f"blend w={w}")

    return specs[:50]


def build_pnc_a1rwpnze() -> list[dict[str, Any]]:
    """50 PnC for A1rWPNZE (scl12_buzz + 3d reversal, already 8/8 PASS at 1.77/1.13 SC=0.65)."""
    buzz = "ts_backfill(scl12_buzz, 15)"
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str) -> None:
        expr = f"scale(winsorize(group_neutralize({sig}, {neut.lower()}), std=2.5))"
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": "A1rWPNZE",
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"A1rWPNZE PnC: {note} ({neut}, D={decay})",
            })

    for dly, sm, rev_d, neut, dec, tr in [
        (1, 15, 3, "INDUSTRY", 45, 0.04), (2, 15, 3, "INDUSTRY", 45, 0.04), (4, 15, 3, "INDUSTRY", 45, 0.04),
        (7, 15, 3, "INDUSTRY", 45, 0.04), (0, 20, 3, "INDUSTRY", 40, 0.04), (0, 25, 3, "INDUSTRY", 35, 0.04),
        (0, 10, 3, "INDUSTRY", 50, 0.04), (0, 15, 3, "SUBINDUSTRY", 45, 0.04), (2, 15, 3, "SUBINDUSTRY", 45, 0.04),
        (5, 15, 3, "SUBINDUSTRY", 45, 0.04), (0, 20, 3, "SUBINDUSTRY", 40, 0.04), (0, 15, 3, "MARKET", 40, 0.04),
        (2, 15, 3, "MARKET", 40, 0.04), (0, 20, 3, "MARKET", 35, 0.04), (0, 15, 2, "INDUSTRY", 45, 0.04),
        (0, 15, 4, "INDUSTRY", 45, 0.04), (0, 15, 5, "INDUSTRY", 40, 0.04), (0, 15, 3, "SECTOR", 45, 0.04),
    ]:
        b_leg = f"ts_decay_linear(ts_rank({buzz}, 20), {sm})" if dly == 0 else f"ts_decay_linear(ts_rank(ts_delay({buzz}, {dly}), 20), {sm})"
        add(f"{b_leg} + ts_rank(-ts_delta(close, {rev_d}), 10)", neut, dec, tr, f"dly={dly} sm={sm} rev={rev_d}")

    for w_b, neut, dec in [
        (0.2, "INDUSTRY", 45), (0.3, "INDUSTRY", 45), (0.4, "INDUSTRY", 45), (0.6, "INDUSTRY", 45), (0.7, "INDUSTRY", 45),
        (0.2, "SUBINDUSTRY", 45), (0.3, "SUBINDUSTRY", 45), (0.4, "SUBINDUSTRY", 45), (0.6, "SUBINDUSTRY", 45),
        (0.3, "MARKET", 40), (0.4, "MARKET", 40), (0.6, "MARKET", 40),
    ]:
        b_leg = f"ts_decay_linear(ts_rank({buzz}, 20), 15)"
        r_leg = "ts_rank(-ts_delta(close, 3), 10)"
        add(f"{w_b} * {b_leg} + {round(1-w_b, 1)} * {r_leg}", neut, dec, 0.04, f"w={w_b}")

    for win, neut, dec in [
        (10, "INDUSTRY", 40), (20, "INDUSTRY", 35), (40, "INDUSTRY", 30), (60, "INDUSTRY", 25),
        (20, "SUBINDUSTRY", 35), (40, "SUBINDUSTRY", 30), (20, "MARKET", 35), (40, "MARKET", 30),
    ]:
        add(f"ts_mean(ts_rank({buzz}, 20), {win}) + ts_rank(-ts_delta(close, 3), 10)", neut, dec, 0.04, f"ts_mean({win})")

    return specs[:50]


def build_pnc_j2oael3w() -> list[dict[str, Any]]:
    """50 PnC for j2oAel3W (put_30 - put_120 term structure + 3d rev, Fit=0.93)."""
    ts_iv = "ts_backfill(implied_volatility_put_30 - implied_volatility_put_120, 15)"
    cap = 'bucket(rank(cap), range="0.1,1,0.2")'
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str, use_cap: bool = True) -> None:
        grp = cap if use_cap else neut.lower()
        expr = f"scale(winsorize(group_neutralize({sig}, {grp}), std=2.5))"
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": "j2oAel3W",
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"j2oAel3W PnC: {note} ({neut}, D={decay})",
            })

    for win, neut, dec in [
        (10, "INDUSTRY", 35), (20, "INDUSTRY", 30), (40, "INDUSTRY", 25), (60, "INDUSTRY", 25),
        (20, "SUBINDUSTRY", 35), (40, "SUBINDUSTRY", 30), (60, "SUBINDUSTRY", 25),
        (20, "MARKET", 30), (40, "MARKET", 25), (60, "MARKET", 25),
    ]:
        add(f"rank(ts_mean({ts_iv}, {win})) + rank(ts_zscore(-ts_delta(close, 3), 10))", neut, dec, 0.05, f"ts_mean({win})")
        add(f"rank(ts_mean({ts_iv}, {win})) + rank(ts_zscore(-ts_delta(close, 3), 10))", neut, dec, 0.05, f"ts_mean({win}) direct", use_cap=False)

    for dly, neut, dec in [
        (0, "INDUSTRY", 45), (0, "INDUSTRY", 55), (1, "INDUSTRY", 40), (3, "INDUSTRY", 40), (6, "INDUSTRY", 45),
        (0, "SUBINDUSTRY", 45), (2, "SUBINDUSTRY", 40), (5, "SUBINDUSTRY", 45),
        (0, "MARKET", 40), (2, "MARKET", 40), (5, "MARKET", 45),
    ]:
        leg = ts_iv if dly == 0 else f"ts_delay({ts_iv}, {dly})"
        add(f"rank(ts_zscore({leg}, 20)) + rank(ts_zscore(-ts_delta(close, 3), 10))", neut, dec, 0.05, f"dly={dly}")

    for w, neut, dec in [(0.3, "INDUSTRY", 40), (0.5, "INDUSTRY", 40), (0.7, "INDUSTRY", 40), (0.3, "SUBINDUSTRY", 45), (0.3, "MARKET", 40)]:
        add(f"{w} * rank(ts_zscore({ts_iv}, 20)) + {round(1-w, 1)} * rank(ts_zscore(-ts_delta(close, 3), 10))", neut, dec, 0.05, f"w={w}", use_cap=False)

    return specs[:50]


def build_pnc_qmy1n3ka() -> list[dict[str, Any]]:
    """50 PnC for qMY1n3KA (pv1 volume surge + 3d reversal, 8/8 PASS at 1.75/1.06 SC=0.66)."""
    vol = "ts_decay_linear(volume / ts_mean(volume, 20), 10)"
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str) -> None:
        expr = f"scale(winsorize(group_neutralize({sig}, {neut.lower()}), std=2.5))"
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": "qMY1n3KA",
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"qMY1n3KA PnC: {note} ({neut}, D={decay})",
            })

    for w_r, rev_d, neut, dec, tr in [
        (0.5, 3, "SUBINDUSTRY", 40, 0.05), (0.6, 3, "SUBINDUSTRY", 40, 0.05), (0.8, 3, "SUBINDUSTRY", 45, 0.05),
        (0.5, 3, "INDUSTRY", 35, 0.05), (0.6, 3, "INDUSTRY", 40, 0.05), (0.8, 3, "INDUSTRY", 45, 0.05),
        (0.5, 3, "MARKET", 35, 0.05), (0.7, 3, "MARKET", 40, 0.05), (0.8, 3, "MARKET", 45, 0.05),
        (0.7, 5, "SUBINDUSTRY", 35, 0.05), (0.7, 5, "INDUSTRY", 30, 0.05), (0.6, 5, "INDUSTRY", 35, 0.05),
        (0.7, 2, "SUBINDUSTRY", 45, 0.05), (0.7, 2, "INDUSTRY", 45, 0.05), (0.7, 3, "SECTOR", 40, 0.05),
    ]:
        sig = f"{w_r} * rank(ts_zscore(-ts_delta(close, {rev_d}), 10)) + {round(1-w_r, 1)} * rank(ts_zscore({vol}, 5))"
        add(sig, neut, dec, tr, f"w={w_r} rev={rev_d}")

    for sm_v, sm_r, neut, dec in [
        (15, 5, "SUBINDUSTRY", 35), (20, 8, "SUBINDUSTRY", 30), (15, 5, "INDUSTRY", 35),
        (20, 8, "INDUSTRY", 30), (15, 10, "INDUSTRY", 25), (15, 5, "MARKET", 30),
    ]:
        sig = f"0.7 * rank(ts_decay_linear(ts_zscore(-ts_delta(close, 3), 10), {sm_r})) + 0.3 * rank(ts_zscore(ts_decay_linear(volume / ts_mean(volume, 20), {sm_v}), 5))"
        add(sig, neut, dec, 0.05, f"smooth v={sm_v} r={sm_r}")

    for dly, neut, dec in [(1, "SUBINDUSTRY", 40), (2, "SUBINDUSTRY", 40), (1, "INDUSTRY", 35), (2, "INDUSTRY", 35), (1, "MARKET", 35)]:
        sig = f"0.7 * rank(ts_delay(ts_zscore(-ts_delta(close, 3), 10), {dly})) + 0.3 * rank(ts_zscore({vol}, 5))"
        add(sig, neut, dec, 0.05, f"delay={dly}")

    return specs[:50]


def build_pnc_orthogonal(name: str, factor_expr: str, default_z: int = 60) -> list[dict[str, Any]]:
    """50 orthogonal PnC specs WITHOUT 3-day close reversal (acceleration, VWAP-range, 20d/60d trend, volume-gate)."""
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int, float]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str) -> None:
        expr = f"scale(winsorize(group_neutralize({sig}, {neut.lower()}), std=2.5))"
        key = (expr, neut.upper(), int(decay), float(trunc))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": name,
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"{name} [ORTH]: {note} ({neut}, D={decay}, T={trunc})",
            })

    # 1. Pure factor acceleration / surprise (no price leg — lowest SC!) (14 specs)
    for k, z, neut, dec, tr in [
        (5, 60, "INDUSTRY", 20, 0.06), (10, 60, "INDUSTRY", 20, 0.06), (20, 60, "INDUSTRY", 25, 0.06),
        (40, 120, "INDUSTRY", 25, 0.06), (10, 60, "SUBINDUSTRY", 25, 0.06), (20, 60, "SUBINDUSTRY", 25, 0.06),
        (20, 120, "MARKET", 30, 0.06), (40, 120, "MARKET", 30, 0.06), (20, 60, "SECTOR", 25, 0.06),
    ]:
        sig = f"rank(ts_zscore(ts_delta({factor_expr}, {k}), {z})) + 0.5 * rank(ts_zscore({factor_expr}, {z}))"
        add(sig, neut, dec, tr, f"accel k={k} z={z}")

    for w, neut, dec in [(20, "INDUSTRY", 20), (60, "INDUSTRY", 25), (60, "SUBINDUSTRY", 25), (120, "MARKET", 30), (60, "SECTOR", 25)]:
        sig = f"group_rank({factor_expr} - ts_mean({factor_expr}, {w}), {neut.lower()})"
        add(sig, neut, dec, 0.06, f"surprise w={w}")

    # 2. Factor + intraday VWAP-range microstructure (12 specs)
    vr = "(vwap - close) / (high - low + 0.001 * close)"
    for z, v_z, neut, dec in [
        (default_z, 60, "INDUSTRY", 25), (default_z, 60, "SUBINDUSTRY", 30), (default_z, 60, "MARKET", 30),
        (default_z, 30, "INDUSTRY", 20), (default_z, 30, "SUBINDUSTRY", 25), (default_z, 90, "INDUSTRY", 30),
    ]:
        add(f"rank(ts_zscore({factor_expr}, {z})) + rank(ts_zscore({vr}, {v_z}))", neut, dec, 0.06, f"vwap_rng vz={v_z}")
        add(f"0.6 * rank(ts_zscore({factor_expr}, {z})) + 0.4 * rank(ts_zscore({vr}, {v_z}))", neut, dec, 0.06, f"vwap_rng_60_40 vz={v_z}")

    # 3. Factor + medium/long horizon price leg (20d reversal / 60d momentum) (12 specs)
    for p_d, sign, neut, dec in [
        (20, -1, "INDUSTRY", 25), (20, -1, "SUBINDUSTRY", 30), (20, -1, "MARKET", 30),
        (10, -1, "INDUSTRY", 25), (10, -1, "SUBINDUSTRY", 30), (10, -1, "MARKET", 30),
        (60, 1, "INDUSTRY", 25), (60, 1, "SUBINDUSTRY", 30), (60, 1, "MARKET", 30),
        (120, 1, "INDUSTRY", 30), (120, 1, "SUBINDUSTRY", 35), (120, 1, "SECTOR", 30),
    ]:
        p_leg = f"ts_zscore({sign} * ts_delta(close, {p_d}), 60)"
        add(f"rank(ts_zscore({factor_expr}, {default_z})) + rank({p_leg})", neut, dec, 0.06, f"horizon d={p_d} s={sign}")

    # 4. Volume-gated / interaction factor (12 specs)
    vol_r = "volume / (adv20 + 1)"
    for neut, dec in [("INDUSTRY", 25), ("SUBINDUSTRY", 30), ("MARKET", 30), ("SECTOR", 30)]:
        add(f"rank(ts_zscore({factor_expr}, {default_z})) * (0.5 + rank({vol_r}))", neut, dec, 0.06, "vol_interact")
        add(f"rank(ts_decay_linear(trade_when(volume > adv20, ts_zscore({factor_expr}, {default_z}), -1), 10))", neut, dec, 0.06, "vol_gate_gt_adv20")
        add(f"0.7 * rank(ts_zscore({factor_expr}, {default_z})) + 0.3 * rank(ts_zscore(-1 * parkinson_volatility_60, 60))", neut, dec, 0.06, "low_vol_pair")

    return specs[:50]


def build_pnc_cross_pair(name: str, fa: str, za: int, fb: str, zb: int) -> list[dict[str, Any]]:
    """50 cross-factor PnC combinations pairing two orthogonal winning datasets (no 3d close reversal)."""
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int, float]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str) -> None:
        expr = f"scale(winsorize(group_neutralize({sig}, {neut.lower()}), std=2.5))"
        key = (expr, neut.upper(), int(decay), float(trunc))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": name,
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"{name} [PAIR]: {note} ({neut}, D={decay}, T={trunc})",
            })

    ta = f"ts_zscore({fa}, {za})"
    tb = f"ts_zscore({fb}, {zb})"

    # 1. Rank-blended weights across Industry / Subindustry / Market / Sector (24 specs)
    for wa, wb in [(0.5, 0.5), (0.6, 0.4), (0.4, 0.6), (0.7, 0.3), (0.3, 0.7), (0.8, 0.2)]:
        for neut, dec, tr in [
            ("INDUSTRY", 25, 0.06), ("SUBINDUSTRY", 30, 0.06),
            ("MARKET", 30, 0.06), ("SECTOR", 30, 0.06),
        ]:
            add(f"{wa} * rank({ta}) + {wb} * rank({tb})", neut, dec, tr, f"w={wa}/{wb}")

    # 2. Group-rank + zscore + signed_power (16 specs)
    for neut, dec in [("INDUSTRY", 25), ("SUBINDUSTRY", 30), ("MARKET", 30), ("INDUSTRY", 35)]:
        add(f"group_rank({ta}, {neut.lower()}) + group_rank({tb}, {neut.lower()})", neut, dec, 0.06, "grp_rank_both")
        add(f"0.6 * group_rank({ta}, {neut.lower()}) + 0.4 * rank({tb})", neut, dec, 0.06, "grp_a_rank_b")
        add(f"signed_power({ta}, 0.5) + signed_power({tb}, 0.5)", neut, dec, 0.06, "pwr05")
        add(f"{ta} + {tb}", neut, dec, 0.06, "zscore_sum")

    # 3. Smoothed / delayed variants (10 specs)
    for sm, neut, dec in [
        (10, "INDUSTRY", 20), (15, "SUBINDUSTRY", 25), (20, "INDUSTRY", 25),
        (15, "MARKET", 25), (25, "INDUSTRY", 20),
    ]:
        add(f"rank(ts_decay_linear({ta}, {sm})) + rank(ts_decay_linear({tb}, {sm}))", neut, dec, 0.05, f"smooth={sm}")
    for dly, neut, dec in [(1, "INDUSTRY", 25), (2, "INDUSTRY", 25), (1, "SUBINDUSTRY", 30), (2, "SUBINDUSTRY", 30), (1, "MARKET", 30)]:
        add(f"rank(ts_zscore(ts_delay({fa}, {dly}), {za})) + rank(ts_zscore(ts_delay({fb}, {dly}), {zb}))", neut, dec, 0.06, f"delay={dly}")

    return specs[:50]


PRESETS = {
    "ZYX131Zx_cap": build_pnc_iv60_cap,
    "A1rWPNZE": build_pnc_a1rwpnze,
    "j2oAel3W": build_pnc_j2oael3w,
    "qMY1n3KA": build_pnc_qmy1n3ka,
    "E5NpGGYP": build_pnc_for_e5npggyp,
    "mLdmelN5": build_pnc_for_mldmeln5,
    "rK0eoEL8": build_pnc_for_rk0eoel8,
    "0mx5MGr6": lambda: build_pnc_generic_two_leg("0mx5MGr6", "ts_backfill(operating_income, 15) / cap", 20),
    "e7NbOw1z": lambda: build_pnc_generic_two_leg("e7NbOw1z", "ts_backfill(operating_income / close, 15)", 40),
    "pwxRalXX": lambda: build_pnc_generic_two_leg("pwxRalXX", "ts_decay_linear(ts_backfill(scl12_buzz, 15), 15)", 20),
    "xAV3Vvdp": lambda: build_pnc_generic_two_leg("xAV3Vvdp", "ts_decay_linear(vec_avg(scl12_alltype_buzzvec), 15)", 20),
    "ZYX131Zx": lambda: build_pnc_generic_two_leg("ZYX131Zx", "ts_backfill(implied_volatility_call_60 - implied_volatility_put_60, 15)", 20),
    "pcr_oi_120": lambda: build_pnc_generic_two_leg("pcr_oi_120", "ts_backfill(pcr_oi_120, 15)", 40),
    "ebitda_ev": lambda: build_pnc_generic_two_leg("ebitda_ev", "ts_backfill(ebitda / enterprise_value, 15)", 60),
    "parkinson_vol": lambda: build_pnc_generic_two_leg("parkinson_vol", "-1 * ts_backfill(parkinson_volatility_60, 15)", 30),
    "buzzvec_smooth": lambda: build_pnc_generic_two_leg("buzzvec_smooth", "ts_decay_linear(vec_avg(scl12_alltype_buzzvec), 25)", 20),
    "eps_disp": lambda: build_pnc_generic_two_leg("eps_disp", "-1 * ts_backfill((anl4_afv4_eps_high - anl4_afv4_eps_low) / (abs(anl4_afv4_eps_mean) + 0.01), 15)", 40),
    "accruals_assets": lambda: build_pnc_generic_two_leg("accruals_assets", "-1 * ts_backfill(accrued_liabilities_total / assets, 15)", 60),
    "retained_assets": lambda: build_pnc_generic_two_leg("retained_assets", "ts_backfill(retained_earnings / assets, 15)", 60),
    "ni_disp": lambda: build_pnc_generic_two_leg("ni_disp", "-1 * ts_backfill(adj_net_income_stddev / (abs(adj_net_income_avg) + 0.01), 15)", 40),
    "npmdNJwE": lambda: build_pnc_generic_two_leg("npmdNJwE", "ts_backfill(operating_income / sharesout, 15)", 60),
    "nws12_ah": lambda: build_pnc_generic_two_leg("nws12_ah", "ts_decay_linear(vec_avg(nws12_afterhsz_sl), 15)", 20),
    "iv_120_skew": lambda: build_pnc_generic_two_leg("iv_120_skew", "ts_backfill(implied_volatility_call_120 - implied_volatility_put_120, 15)", 20),
    "vwap_range": lambda: build_pnc_generic_two_leg("vwap_range", "(vwap - close) / (high - low + 0.001 * close)", 60),
    "eps_yield": lambda: build_pnc_generic_two_leg("eps_yield", "ts_backfill(actual_eps_value_quarterly / close, 15)", 60),
    "cfps_yield": lambda: build_pnc_generic_two_leg("cfps_yield", "ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15)", 60),
    "vrp_30_60": lambda: build_pnc_generic_two_leg("vrp_30_60", "ts_backfill(implied_volatility_call_30 / (parkinson_volatility_60 + 0.01), 15)", 20),
    "put_60_120": lambda: build_pnc_generic_two_leg("put_60_120", "ts_backfill(implied_volatility_put_60 - implied_volatility_put_120, 15)", 20),
    "call_30_120": lambda: build_pnc_generic_two_leg("call_30_120", "ts_backfill(implied_volatility_call_30 - implied_volatility_call_120, 15)", 20),
    "sales_cap": lambda: build_pnc_generic_two_leg("sales_cap", "ts_backfill(actual_sales_value_quarterly / cap, 15)", 60),
    "liab_assets": lambda: build_pnc_generic_two_leg("liab_assets", "-1 * ts_backfill(liabilities / assets, 15)", 60),
    "cfps_disp": lambda: build_pnc_generic_two_leg("cfps_disp", "-1 * ts_backfill((anl4_afv4_cfps_high - anl4_afv4_cfps_low) / (abs(anl4_afv4_cfps_mean) + 0.01), 15)", 40),
    "div_disp": lambda: build_pnc_generic_two_leg("div_disp", "-1 * ts_backfill(anl4_afv4_div_std / (abs(anl4_afv4_div_mean) + 0.01), 15)", 40),
    "div_yield": lambda: build_pnc_generic_two_leg("div_yield", "ts_backfill(actual_dividend_value_quarterly / close, 15)", 60),
    "call_60_120": lambda: build_pnc_generic_two_leg("call_60_120", "ts_backfill(implied_volatility_call_60 - implied_volatility_call_120, 15)", 20),
    "fwd_eps_yield": lambda: build_pnc_generic_two_leg("fwd_eps_yield", "ts_backfill(anl4_afv4_eps_mean / close, 15)", 60),
    "fwd_cfps_yield": lambda: build_pnc_generic_two_leg("fwd_cfps_yield", "ts_backfill(anl4_afv4_cfps_mean / close, 15)", 60),
    "fwd_ni_yield": lambda: build_pnc_generic_two_leg("fwd_ni_yield", "ts_backfill(adj_net_income_avg / cap, 15)", 60),
    "sales_annual_cap": lambda: build_pnc_generic_two_leg("sales_annual_cap", "ts_backfill(actual_sales_value_annual / cap, 15)", 60),
    "vrp_120": lambda: build_pnc_generic_two_leg("vrp_120", "ts_backfill(implied_volatility_call_120, 15) - ts_backfill(parkinson_volatility_120, 15)", 20),
    "eps_coverage": lambda: build_pnc_generic_two_leg("eps_coverage", "ts_backfill(anl4_afv4_eps_number, 15)", 60),
    "cfps_coverage": lambda: build_pnc_generic_two_leg("cfps_coverage", "ts_backfill(anl4_afv4_cfps_number, 15)", 60),
    "ni_ft_yield": lambda: build_pnc_generic_two_leg("ni_ft_yield", "ts_backfill(anl4_adjusted_netincome_ft / cap, 15)", 60),
    "div_coverage": lambda: build_pnc_generic_two_leg("div_coverage", "ts_backfill(anl4_afv4_div_number, 15)", 60),
    "fwd_div_yield": lambda: build_pnc_generic_two_leg("fwd_div_yield", "ts_backfill(anl4_afv4_div_mean / close, 15)", 60),
    "open_close_gap": lambda: build_pnc_generic_two_leg("open_close_gap", "(open - close) / close", 20),
    "iv30_orth": lambda: build_pnc_orthogonal("iv30_orth", "ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15)", 20),
    "fwd_eps_orth": lambda: build_pnc_orthogonal("fwd_eps_orth", "ts_backfill(anl4_afv4_eps_mean / close, 15)", 60),
    "fwd_cfps_orth": lambda: build_pnc_orthogonal("fwd_cfps_orth", "ts_backfill(anl4_afv4_cfps_mean / close, 15)", 60),
    "ebitda_orth": lambda: build_pnc_orthogonal("ebitda_orth", "ts_backfill(ebitda / enterprise_value, 15)", 60),
    "cfps_orth": lambda: build_pnc_orthogonal("cfps_orth", "ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15)", 60),
    "nws12_orth": lambda: build_pnc_orthogonal("nws12_orth", "ts_decay_linear(vec_avg(nws12_afterhsz_sl), 15)", 20),
    "buzz_orth": lambda: build_pnc_orthogonal("buzz_orth", "ts_decay_linear(ts_backfill(scl12_buzz, 15), 15)", 20),
    "fwd_ni_orth": lambda: build_pnc_orthogonal("fwd_ni_orth", "ts_backfill(adj_net_income_avg / cap, 15)", 60),
    "pair_vrp_cfps": lambda: build_pnc_cross_pair(
        "pair_vrp_cfps",
        "ts_backfill(implied_volatility_call_120, 15) - ts_backfill(parkinson_volatility_120, 15)", 20,
        "ts_backfill(anl4_afv4_cfps_mean / close, 15)", 60,
    ),
    "pair_ebitda_nws": lambda: build_pnc_cross_pair(
        "pair_ebitda_nws",
        "ts_backfill(ebitda / enterprise_value, 15)", 60,
        "ts_decay_linear(vec_avg(nws12_afterhsz_sl), 15)", 20,
    ),
    "pair_disp_vrp": lambda: build_pnc_cross_pair(
        "pair_disp_vrp",
        "-1 * ts_backfill((anl4_afv4_cfps_high - anl4_afv4_cfps_low) / (abs(anl4_afv4_cfps_mean) + 0.01), 15)", 40,
        "ts_backfill(implied_volatility_call_120, 15) - ts_backfill(parkinson_volatility_120, 15)", 20,
    ),
    "pair_iv60_ni": lambda: build_pnc_cross_pair(
        "pair_iv60_ni",
        "ts_backfill(implied_volatility_call_60 - implied_volatility_put_60, 15)", 20,
        "ts_backfill(adj_net_income_avg / cap, 15)", 60,
    ),
    "goodwill_assets": lambda: build_pnc_generic_two_leg("goodwill_assets", "-1 * ts_backfill(acquired_goodwill_value / assets, 15)", 60),
    "intangible_assets": lambda: build_pnc_generic_two_leg("intangible_assets", "-1 * ts_backfill(acquired_finite_intangible_assets_total / assets, 15)", 60),
    "af_eps_yield": lambda: build_pnc_generic_two_leg("af_eps_yield", "ts_backfill(anl4_af_eps_value / close, 15)", 60),
    "af_cfps_yield": lambda: build_pnc_generic_two_leg("af_cfps_yield", "ts_backfill(anl4_af_cfps_value / close, 15)", 60),
    "af_div_yield": lambda: build_pnc_generic_two_leg("af_div_yield", "ts_backfill(anl4_af_div_value / close, 15)", 60),
    "ni_median_yield": lambda: build_pnc_generic_two_leg("ni_median_yield", "ts_backfill(adj_net_income_median / cap, 15)", 60),
    "eps_median_yield": lambda: build_pnc_generic_two_leg("eps_median_yield", "ts_backfill(anl4_afv4_median_eps / close, 15)", 60),
    "sales_ev": lambda: build_pnc_generic_two_leg("sales_ev", "ts_backfill(actual_sales_value_quarterly / enterprise_value, 15)", 60),
    "oi_ev": lambda: build_pnc_generic_two_leg("oi_ev", "ts_backfill(operating_income / enterprise_value, 15)", 60),
    "ebitda_assets": lambda: build_pnc_generic_two_leg("ebitda_assets", "ts_backfill(ebitda / assets, 15)", 60),
    "ebitda_cap": lambda: build_pnc_generic_two_leg("ebitda_cap", "ts_backfill(ebitda / cap, 15)", 60),
    "div_median_yield": lambda: build_pnc_generic_two_leg("div_median_yield", "ts_backfill(anl4_afv4_div_median / close, 15)", 60),
    "ebitda_liab": lambda: build_pnc_generic_two_leg("ebitda_liab", "ts_backfill(ebitda / (liabilities + 1), 15)", 60),
    "oi_liab": lambda: build_pnc_generic_two_leg("oi_liab", "ts_backfill(operating_income / (liabilities + 1), 15)", 60),
    "ret_cap": lambda: build_pnc_generic_two_leg("ret_cap", "ts_backfill(retained_earnings / cap, 15)", 60),
    "eps_growth_gap": lambda: build_pnc_generic_two_leg("eps_growth_gap", "ts_backfill((anl4_afv4_eps_mean - anl4_af_eps_value) / close, 15)", 60),
    "cfps_growth_gap": lambda: build_pnc_generic_two_leg("cfps_growth_gap", "ts_backfill((anl4_afv4_cfps_mean - anl4_af_cfps_value) / close, 15)", 60),
    "div_growth_gap": lambda: build_pnc_generic_two_leg("div_growth_gap", "ts_backfill((anl4_afv4_div_mean - anl4_af_div_value) / close, 15)", 60),
    "ebitda_margin": lambda: build_pnc_generic_two_leg("ebitda_margin", "ts_backfill(ebitda / (abs(actual_sales_value_quarterly) + 1), 15)", 60),
    "oi_margin": lambda: build_pnc_generic_two_leg("oi_margin", "ts_backfill(operating_income / (abs(actual_sales_value_quarterly) + 1), 15)", 60),
    "fresh_eps_disp": lambda: build_pnc_fresh_horizon("fresh_eps_disp", "ts_backfill((anl4_afv4_eps_high - anl4_afv4_eps_low) / close, 15)", 60),
    "fresh_ebitda_roa": lambda: build_pnc_fresh_horizon("fresh_ebitda_roa", "ts_backfill(ebitda / assets, 15)", 60),
    "fresh_vrp_60": lambda: build_pnc_fresh_horizon("fresh_vrp_60", "ts_backfill(implied_volatility_call_60 - parkinson_volatility_60, 15)", 60),
    "fresh_oi_liab": lambda: build_pnc_fresh_horizon("fresh_oi_liab", "ts_backfill(operating_income / (liabilities + 1), 15)", 60),
    "m51_idio_risk": lambda: build_pnc_new_dataset("m51_idio_risk", "ts_backfill(unsystematic_risk_last_360_days, 120)", 60),
    "opt9_call_be20": lambda: build_pnc_new_dataset("opt9_call_be20", "ts_backfill((call_breakeven_20 - close) / close, 120)", 60),
    "pv13_cust_mom": lambda: build_pnc_new_dataset("pv13_cust_mom", "ts_backfill(-pv13_custretsig_retsig, 120)", 20),
    "pv13_cust_smooth": lambda: build_pnc_new_dataset("pv13_cust_smooth", "ts_mean(ts_backfill(-pv13_custretsig_retsig, 120), 10)", 20),
    "sm8_social_val": lambda: build_pnc_new_dataset("sm8_social_val", "ts_backfill(snt_social_value, 120)", 20),
    "nws18_earn_sent": lambda: build_pnc_new_dataset("nws18_earn_sent", "ts_backfill(-mean_earnings_evaluation_sentiment, 120)", 20),
    "nws18_earn_smooth": lambda: build_pnc_new_dataset("nws18_earn_smooth", "ts_mean(ts_backfill(-mean_earnings_evaluation_sentiment, 120), 10)", 20),
    "nws18_comp_sent": lambda: build_pnc_new_dataset("nws18_comp_sent", "ts_backfill(mean_composite_sentiment_score, 120)", 20),
    "m51_sys_risk": lambda: build_pnc_new_dataset("m51_sys_risk", "ts_backfill(systematic_risk_last_90_days, 120)", 60),
    "m51_idio_90": lambda: build_pnc_new_dataset("m51_idio_90", "ts_backfill(unsystematic_risk_last_90_days, 120)", 60),
    "m51_beta_60": lambda: build_pnc_new_dataset("m51_beta_60", "ts_backfill(beta_last_60_days_spy, 120)", 60),
    "opt9_fwd30": lambda: build_pnc_new_dataset("opt9_fwd30", "ts_backfill((forward_price_30 - close) / close, 120)", 60),
}


def build_pnc_new_dataset(target: str, core: str, core_z: int = 60) -> list[dict[str, Any]]:
    """Generate 50 fast PnC variations for brand-new untouched datasets (pure factor + 80/20 + intraday + 10d)."""
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str) -> None:
        expr = f"scale(winsorize(group_neutralize({sig}, {neut.lower()}), std=2.5))"
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": target,
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": min(float(trunc), 0.02),
                "thesis": f"{target} NEWDS: {note} ({neut}, D={decay})",
            })

    # 1. Pure 1-leg factor (zero price reversal -> ultra-low SC) (15)
    for win, neut, decay in [
        (20, "INDUSTRY", 15), (60, "INDUSTRY", 25), (120, "INDUSTRY", 25),
        (20, "SUBINDUSTRY", 20), (60, "SUBINDUSTRY", 25), (120, "SUBINDUSTRY", 30),
        (40, "MARKET", 20), (120, "MARKET", 25), (60, "SECTOR", 25),
    ]:
        add(f"rank(ts_zscore({core}, {win}))", neut, decay, 0.05, f"pure_z({win})")
    for win, neut, decay in [(10, "INDUSTRY", 15), (20, "SUBINDUSTRY", 20), (60, "INDUSTRY", 25), (20, "MARKET", 20)]:
        add(f"rank(ts_mean({core}, {win}))", neut, decay, 0.05, f"pure_mean({win})")
    for neut, decay in [("INDUSTRY", 20), ("SUBINDUSTRY", 25)]:
        add(f"rank({core})", neut, decay, 0.05, "pure_raw")

    # 2. 80% new dataset + 20% short/med reversal (SC stays low because 80% is brand new) (15)
    for rev_d in (3, 10):
        for neut, decay in [("INDUSTRY", 20), ("SUBINDUSTRY", 25), ("MARKET", 25), ("SECTOR", 25)]:
            add(
                f"0.80 * rank(ts_zscore({core}, {core_z})) + 0.20 * rank(ts_zscore(-ts_delta(close, {rev_d}), 10))",
                neut, decay, 0.06, f"w80_20_rev{rev_d}",
            )
    for neut, decay in [("INDUSTRY", 25), ("SUBINDUSTRY", 30), ("MARKET", 25), ("INDUSTRY", 35), ("SUBINDUSTRY", 35), ("SECTOR", 30), ("MARKET", 30)]:
        add(
            f"0.70 * rank(ts_zscore({core}, {core_z})) + 0.30 * rank(ts_zscore(-ts_delta(close, 5), 10))",
            neut, decay, 0.06, "w70_30_rev5",
        )

    # 3. Intraday VWAP microstructure + new dataset (10)
    vwap_leg = "ts_zscore(-(close - vwap) / (high - low + 0.001), 10)"
    for neut, decay in [("INDUSTRY", 20), ("SUBINDUSTRY", 25), ("MARKET", 25), ("INDUSTRY", 30), ("SUBINDUSTRY", 30)]:
        add(f"0.75 * rank(ts_zscore({core}, {core_z})) + 0.25 * rank({vwap_leg})", neut, decay, 0.06, "vwap_25")
        add(f"0.60 * rank(ts_zscore({core}, {core_z})) + 0.40 * rank({vwap_leg})", neut, decay, 0.06, "vwap_40")

    # 4. Volume-scaled / signed_power (10)
    for neut, decay in [("INDUSTRY", 20), ("SUBINDUSTRY", 25), ("MARKET", 25), ("INDUSTRY", 30), ("SUBINDUSTRY", 30)]:
        add(f"rank(ts_zscore({core}, {core_z})) * rank(ts_zscore(volume / adv20, 20))", neut, decay, 0.06, "vol_mult")
        add(f"signed_power(rank(ts_zscore({core}, {core_z})) - 0.5, 1.3)", neut, decay, 0.06, "pure_pwr13")

    return specs[:50]


def build_pnc_fresh_horizon(target: str, core: str, core_z: int = 60) -> list[dict[str, Any]]:
    """Generate 75 non-3d-reversal PnC variations (pure factor, 10d/20d horizon, VWAP intraday, vol/volume scaled)."""
    specs: list[dict[str, Any]] = []
    seen_local: set[tuple[str, str, int]] = set()

    def add(sig: str, neut: str, decay: int, trunc: float, note: str) -> None:
        expr = f"scale(winsorize(group_neutralize({sig}, {neut.lower()}), std=2.5))"
        key = (expr, neut.upper(), int(decay))
        if key not in seen_local:
            seen_local.add(key)
            specs.append({
                "target": target,
                "expression": expr,
                "neutralization": neut.upper(),
                "decay": int(decay),
                "truncation": float(trunc),
                "thesis": f"{target} FRESH: {note} ({neut}, D={decay})",
            })

    # 1. Pure 1-leg factor momentum / zscore / rank (zero price reversal -> ultra-low SC) (21)
    for win, neut, decay in [
        (20, "INDUSTRY", 15), (40, "INDUSTRY", 20), (60, "INDUSTRY", 25), (120, "INDUSTRY", 25),
        (20, "SUBINDUSTRY", 20), (60, "SUBINDUSTRY", 25), (120, "SUBINDUSTRY", 30),
        (40, "MARKET", 20), (120, "MARKET", 25), (60, "SECTOR", 25),
    ]:
        add(f"rank(ts_zscore({core}, {win}))", neut, decay, 0.05, f"pure_z({win})")
        add(f"rank(ts_delta({core}, {win}))", neut, decay, 0.05, f"pure_delta({win})")
    add(f"rank(ts_rank({core}, 120))", "INDUSTRY", 25, 0.05, "pure_ts_rank(120)")

    # 2. Medium-term 10d / 20d reversal + core (different horizon from 3d) (18)
    for h_d in (10, 15, 20):
        for neut, decay in [("INDUSTRY", 25), ("SUBINDUSTRY", 30), ("MARKET", 25), ("INDUSTRY", 35), ("SUBINDUSTRY", 40), ("SECTOR", 30)]:
            sig = f"0.6 * rank(ts_zscore({core}, {core_z})) + 0.4 * rank(ts_zscore(-ts_delta(close, {h_d}), 20))"
            add(sig, neut, decay, 0.06, f"rev{h_d}_blend")

    # 3. Intraday VWAP / High-Low / Open-Close microstructure + core (18)
    vwap_leg = "ts_zscore(-(close - vwap) / (high - low + 0.001), 10)"
    oc_leg = "ts_zscore(-(close - open) / (open + 0.001), 10)"
    for leg_name, leg in [("vwap_hl", vwap_leg), ("oc_gap", oc_leg)]:
        for neut, decay in [("INDUSTRY", 20), ("SUBINDUSTRY", 25), ("MARKET", 25), ("INDUSTRY", 30), ("SUBINDUSTRY", 35), ("SECTOR", 25)]:
            add(f"0.65 * rank(ts_zscore({core}, {core_z})) + 0.35 * rank({leg})", neut, decay, 0.06, f"{leg_name}_35")
        for neut, decay in [("INDUSTRY", 25), ("SUBINDUSTRY", 30), ("MARKET", 25)]:
            add(f"0.80 * rank(ts_zscore({core}, {core_z})) + 0.20 * rank({leg})", neut, decay, 0.06, f"{leg_name}_20")

    # 4. Volume-surge / Volatility-scaled multiplicative core (18)
    for neut, decay in [("INDUSTRY", 20), ("SUBINDUSTRY", 25), ("MARKET", 25), ("INDUSTRY", 35), ("SUBINDUSTRY", 35), ("SECTOR", 30)]:
        add(f"rank(ts_zscore({core}, {core_z})) * rank(ts_zscore(volume / adv20, 20))", neut, decay, 0.06, "vol_mult")
        add(f"rank(ts_zscore({core}, {core_z})) - 0.3 * rank(ts_zscore(parkinson_volatility_60, 60))", neut, decay, 0.06, "low_vol_tilt")
        add(f"signed_power(rank(ts_zscore({core}, {core_z})) - 0.5, 1.3)", neut, decay, 0.06, "pure_pwr13")

    return specs[:75]


def longest_10pct_ladder(passing: list[dict[str, Any]]) -> list[dict[str, Any]]:
    eligible = sorted(passing, key=lambda x: (float(x["sharpe"]), -float(x["fitness"])))
    if not eligible:
        return []
    n = len(eligible)
    dp = [1] * n
    parent = [-1] * n
    for i in range(n):
        si = float(eligible[i]["sharpe"])
        for j in range(i):
            sj = float(eligible[j]["sharpe"])
            if si >= 1.10 * sj and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
                parent[i] = j
    best_end = max(range(n), key=lambda k: (dp[k], float(eligible[k]["sharpe"])))
    chain: list[dict[str, Any]] = []
    cur = best_end
    while cur != -1:
        chain.append(eligible[cur])
        cur = parent[cur]
    chain.reverse()
    return chain


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-Alpha Fast PnC Ladder Runner")
    parser.add_argument(
        "--targets",
        nargs="+",
        default=["ZYX131Zx_cap", "A1rWPNZE", "j2oAel3W", "qMY1n3KA"],
        choices=list(PRESETS.keys()),
    )
    parser.add_argument("--per-target", type=int, default=30, help="Max simulations per alpha target (default 30 -> 120 for 4 alphas)")
    args = parser.parse_args()

    sess = authenticate_brain()
    seen_keys: set[tuple[str, str, int]] = set()
    if RUNS_CSV.exists():
        for row in csv.DictReader(RUNS_CSV.open("r", encoding="utf-8")):
            if row.get("expression") and row.get("status") == "COMPLETE":
                seen_keys.add((
                    row["expression"].strip(),
                    (row.get("neutralization") or "SUBINDUSTRY").upper(),
                    int(float(row.get("decay") or 20)),
                ))

    targets = args.targets[:4]
    raw_specs: list[dict[str, Any]] = []
    for t in targets:
        t_specs = PRESETS[t]()[: args.per_target]
        print(f"Prepared {len(t_specs)} PnC variations for {t}.")
        raw_specs.extend(t_specs)

    to_run = [
        s for s in raw_specs
        if (s["expression"].strip(), s["neutralization"].upper(), int(s["decay"])) not in seen_keys
    ]
    print(f"Targets: {', '.join(targets)} | Running {len(to_run)} new PnC possibilities (3 concurrent)...")

    passing_by_target: dict[str, list[dict[str, Any]]] = {t: [] for t in targets}
    for i in range(0, len(to_run), 3):
        batch = to_run[i : i + 3]
        with ThreadPoolExecutor(max_workers=len(batch)) as pool:
            futs = [pool.submit(simulate_one, sess, spec) for spec in batch]
            for fut in as_completed(futs):
                res = fut.result()
                log_result(res)
                if res.get("status") == "AUTH_EXPIRED":
                    print("BRAIN session expired (401). Cleared brain_cookies.json — re-run.")
                    return
                checks = res.get("checks") or {}
                sc_check = checks.get("SELF_CORRELATION")
                passed = (
                    res.get("status") == "COMPLETE"
                    and (res.get("sharpe") or 0) >= 1.25
                    and (res.get("fitness") or 0) >= 1.0
                    and checks.get("LOW_SUB_UNIVERSE_SHARPE") == "PASS"
                    and checks.get("CONCENTRATED_WEIGHT") == "PASS"
                    and sc_check != "FAIL"
                    and 0.01 <= (res.get("turnover") or 0) <= 0.70
                )
                tag = " *** 8/8 PASS ***" if passed else (" [SC FAIL]" if sc_check == "FAIL" else "")
                print(
                    f"[{min(i + len(batch), len(to_run))}/{len(to_run)}] [{res.get('target')}] "
                    f"{res.get('alpha_id') or res.get('status')} | S={res.get('sharpe')} F={res.get('fitness')} "
                    f"TO={res.get('turnover')} SubU={checks.get('LOW_SUB_UNIVERSE_SHARPE')} "
                    f"SC={res.get('self_corr')} [{res.get('neutralization')} D={res.get('decay')}]{tag}"
                )
                if passed:
                    passing_by_target[res.get("target", args.targets[0])].append(res)
        time.sleep(0.4)

    md_lines = [f"# PnC Ladder Results ({', '.join(targets)})", ""]
    for t, items in passing_by_target.items():
        ladder = longest_10pct_ladder(items)
        md_lines.append(f"## {t} — {len(items)} Passing (`+10%` Chain Length: {len(ladder)})")
        md_lines.append("")
        md_lines.append("| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Neut | Decay | Trunc |")
        md_lines.append("|---|---|---|---|---|---|---|---|---|")
        for idx, r in enumerate(ladder, 1):
            md_lines.append(
                f"| Rung {idx} | `{r['alpha_id']}` | {r['sharpe']} | {r['fitness']} | {r.get('turnover')} | "
                f"{r.get('self_corr')} | `{r['neutralization']}` | {r['decay']} | {r.get('truncation')} |"
            )
        md_lines.append("")
        for r in items:
            md_lines.append(f"- `{r['alpha_id']}` (S={r['sharpe']}, F={r['fitness']}, SC={r.get('self_corr')}, {r['neutralization']} D={r['decay']} T={r.get('truncation')}): `{r['expression']}`")
        md_lines.append("")
        print(f"\n=== {t}: {len(items)} passing | Optimal +10% ladder = {len(ladder)} rungs ===")
        for idx, r in enumerate(ladder, 1):
            print(f"  Rung {idx}: {r['alpha_id']} | S={r['sharpe']} F={r['fitness']} SC={r.get('self_corr')}")

    OUTPUT_MD.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"\nSaved ladders -> {OUTPUT_MD}")


if __name__ == "__main__":
    main()
