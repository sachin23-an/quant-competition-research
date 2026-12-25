import argparse
import csv
import getpass
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import requests
from openai import OpenAI

BRAIN_API = "https://api.worldquantbrain.com"
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_MODEL = "nvidia/nemotron-3.5-super-vl-120b-a12b"
PLACEHOLDER = "nvapi-YOUR_KEY_HERE"

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent
FIELDS_CACHE = BASE_DIR / "fields_cache.json"
COOKIES_CACHE = BASE_DIR / "brain_cookies.json"
RUNS_CSV = BASE_DIR / "brain_runs.csv"
WINNERS_MD = BASE_DIR / "brain_winners.md"
PLAYBOOK_MD = REPO_ROOT / "05-worldquant" / "alphas" / "research_playbook.md"
CATALOG_MD = REPO_ROOT / "05-worldquant" / "alphas" / "alpha_catalog.md"

BANNED_OPS = {"vector_neut", "ts_decay_exp_window"}
BANNED_FIELDS = {"adv5", "net_income"}

FALLBACK_FIELDS = {
    "pv": ["close", "open", "high", "low", "vwap", "volume", "adv20", "returns", "cap"],
    "fundamental": ["operating_income", "ebitda", "enterprise_value", "assets", "liabilities", "retained_earnings", "sharesout"],
    "analyst": ["actual_eps_value_quarterly", "anl4_adjusted_netincome_ft", "analyst_revision_rank_derivative"],
    "option": [
        "implied_volatility_call_30", "implied_volatility_put_30",
        "implied_volatility_call_60", "implied_volatility_put_60",
        "implied_volatility_call_120", "implied_volatility_put_120",
        "parkinson_volatility_60", "parkinson_volatility_120", "pcr_oi_120",
    ],
    "news_sentiment": ["scl12_buzz", "scl12_alltype_buzzvec", "nws12_afterhsz_sl"],
}


def resolve_nvidia_key() -> str:
    env_key = os.getenv("NVIDIA_API_KEY", "").strip()
    if env_key and env_key != PLACEHOLDER:
        return env_key
    opencode_path = Path.home() / ".config" / "opencode" / "opencode.json"
    if opencode_path.exists():
        cfg = json.loads(opencode_path.read_text(encoding="utf-8"))
        key = cfg.get("provider", {}).get("nvidia", {}).get("options", {}).get("apiKey", "").strip()
        if key and key != PLACEHOLDER:
            return key
    raise RuntimeError("NVIDIA API key not found in NVIDIA_API_KEY or opencode.json")


def load_research_context() -> str:
    parts = []
    if PLAYBOOK_MD.exists():
        parts.append("## Research Playbook (GitHub + Scribd Synthesis)\n" + PLAYBOOK_MD.read_text(encoding="utf-8")[:3500])
    if CATALOG_MD.exists():
        parts.append("## Existing Alpha Catalog (Avoid duplicating these)\n" + CATALOG_MD.read_text(encoding="utf-8")[:2500])
    return "\n\n".join(parts)


def authenticate_brain() -> requests.Session:
    sess = requests.Session()
    if COOKIES_CACHE.exists():
        try:
            cookies = json.loads(COOKIES_CACHE.read_text(encoding="utf-8"))
            sess.cookies.update(cookies)
            if sess.get(f"{BRAIN_API}/users/self", timeout=15).status_code == 200:
                print("Authenticated with WorldQuant BRAIN (saved session).")
                return sess
        except Exception:
            pass

    email = os.getenv("BRAIN_EMAIL") or input("BRAIN Email: ").strip()
    password = os.getenv("BRAIN_PASSWORD") or getpass.getpass("BRAIN Password: ")
    sess = requests.Session()
    sess.auth = (email, password)
    resp = sess.post(f"{BRAIN_API}/authentication", timeout=30)
    if resp.status_code == 201 and "Location" in resp.headers:
        biometric_url = resp.headers["Location"]
        print(f"\n[Action Required] Complete verification in Brave:\n{biometric_url}")
        input("Press Enter here AFTER completing verification in your browser...")
        resp = sess.post(biometric_url, timeout=30)
    if resp.status_code not in (200, 201):
        raise RuntimeError(f"BRAIN auth failed ({resp.status_code}): {resp.text[:300]}")
    COOKIES_CACHE.write_text(json.dumps(sess.cookies.get_dict()), encoding="utf-8")
    print("Authenticated with WorldQuant BRAIN (session saved).")
    return sess


def fetch_fields(sess: requests.Session, refresh: bool = False) -> dict[str, list[str]]:
    if FIELDS_CACHE.exists() and not refresh:
        cached = json.loads(FIELDS_CACHE.read_text(encoding="utf-8"))
        if any(cached.values()):
            return cached

    catalog: dict[str, list[str]] = {k: list(v) for k, v in FALLBACK_FIELDS.items()}
    for offset in (0, 50, 100, 150):
        params = {
            "instrumentType": "EQUITY",
            "region": "USA",
            "delay": 1,
            "universe": "TOP3000",
            "limit": 50,
            "offset": offset,
        }
        r = sess.get(f"{BRAIN_API}/data-fields", params=params, timeout=30)
        if r.status_code != 200:
            continue
        for item in r.json().get("results", []):
            fid = item.get("id")
            if not fid or fid in BANNED_FIELDS or item.get("type") != "MATRIX":
                continue
            cat = (item.get("category") or {}).get("id") or "other"
            bucket_list = catalog.setdefault(cat, [])
            if fid not in bucket_list and len(bucket_list) < 30:
                bucket_list.append(fid)

    FIELDS_CACHE.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    return catalog


def _req(sess: requests.Session, method: str, url: str, **kwargs: Any) -> requests.Response:
    for attempt in range(4):
        try:
            return sess.request(method, url, timeout=30, **kwargs)
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("Unreachable")


def simulate_one(sess: requests.Session, spec: dict[str, Any]) -> dict[str, Any]:
    expr = spec["expression"].strip()
    if "cap_group" in expr and "cap_group =" not in expr and "cap_group=" not in expr:
        expr = 'cap_group = bucket(rank(cap), range="0.1,1,0.2"); ' + expr
    if expr.count("(") != expr.count(")"):
        return {"status": "SKIPPED", "error": "Unbalanced parentheses", **spec}
    for bad in BANNED_OPS:
        if bad in expr:
            return {"status": "SKIPPED", "error": f"Banned operator: {bad}", **spec}

    payload = {
        "type": "REGULAR",
        "settings": {
            "instrumentType": "EQUITY",
            "region": "USA",
            "universe": spec.get("universe", "TOP3000"),
            "delay": 1,
            "decay": int(spec.get("decay", 15)),
            "neutralization": spec.get("neutralization", "SUBINDUSTRY").upper(),
            "truncation": float(spec.get("truncation", 0.05)),
            "pasteurization": "ON",
            "unitHandling": "VERIFY",
            "nanHandling": "ON" if str(spec.get("nan_handling", "OFF")).upper() == "ON" else "OFF",
            "language": "FASTEXPR",
            "visualization": False,
        },
        "regular": expr,
    }

    try:
        r = _req(sess, "POST", f"{BRAIN_API}/simulations", json=payload)
        for _ in range(8):
            if r.status_code != 429:
                break
            time.sleep(15)
            r = _req(sess, "POST", f"{BRAIN_API}/simulations", json=payload)
        if r.status_code == 401:
            COOKIES_CACHE.unlink(missing_ok=True)
            return {"status": "AUTH_EXPIRED", "error": f"Submit sim failed 401: {r.text[:200]}", **spec}
        if r.status_code not in (200, 201) or "Location" not in r.headers:
            return {"status": "ERROR", "error": f"Submit sim failed {r.status_code}: {r.text[:200]}", **spec}

        sim_url = r.headers["Location"]
        poll_start = time.time()
        while True:
            if time.time() - poll_start > 420:
                return {"status": "ERROR", "error": "Simulation poll timeout (420s)", **spec}
            poll = _req(sess, "GET", sim_url)
            if poll.status_code == 401:
                COOKIES_CACHE.unlink(missing_ok=True)
                return {"status": "AUTH_EXPIRED", "error": "Poll failed 401", **spec}
            retry_after = float(poll.headers.get("Retry-After", 0) or 0)
            if retry_after > 0:
                time.sleep(min(retry_after, 10))
                continue
            data = poll.json()
            if data.get("status") in ("COMPLETE", "ERROR", "FAIL"):
                break
            time.sleep(2)

        if data.get("status") != "COMPLETE" or not data.get("alpha"):
            return {"status": "ERROR", "error": data.get("message", "Simulation error"), **spec}

        alpha_id = data["alpha"]
        alpha = _req(sess, "GET", f"{BRAIN_API}/alphas/{alpha_id}").json()
        is_data = alpha.get("is", {})
        checks = {c["name"]: c["result"] for c in is_data.get("checks", [])}
        sharpe, fitness = is_data.get("sharpe"), is_data.get("fitness")
        self_corr = None

        if (sharpe or 0) >= 1.25 and (fitness or 0) >= 1.0 and checks.get("LOW_SUB_UNIVERSE_SHARPE") == "PASS":
            chk = _req(sess, "GET", f"{BRAIN_API}/alphas/{alpha_id}/check")
            while chk.headers.get("Retry-After"):
                time.sleep(min(float(chk.headers["Retry-After"]), 10))
                chk = _req(sess, "GET", f"{BRAIN_API}/alphas/{alpha_id}/check")
            if chk.status_code == 200:
                for c in chk.json().get("is", {}).get("checks", []):
                    checks[c["name"]] = c["result"]
                    if c["name"] == "SELF_CORRELATION":
                        self_corr = c.get("value")
    except Exception as exc:
        return {"status": "ERROR", "error": f"Network/API error: {exc}", **spec}

    return {
        **spec,
        "status": "COMPLETE",
        "alpha_id": alpha_id,
        "sharpe": sharpe,
        "fitness": fitness,
        "turnover": is_data.get("turnover"),
        "returns": is_data.get("returns"),
        "drawdown": is_data.get("drawdown"),
        "margin": is_data.get("margin"),
        "self_corr": self_corr,
        "checks": checks,
    }


def propose_batch(
    client: OpenAI,
    model: str,
    research_ctx: str,
    fields: dict[str, list[str]],
    candidates: list[dict[str, Any]],
    recent: list[dict[str, Any]],
    batch_size: int,
    temp: float = 0.5,
    extra_hint: str = "",
) -> list[dict[str, Any]]:
    mode = "IMPROVISE" if candidates else "EXPLORE"
    focus_block = (
        f"MODE=IMPROVISE: Focus ONLY on fixing and improving these high-potential candidates (|Sharpe| >= 1.0):\n{json.dumps(candidates, indent=1)}"
        if candidates
        else "MODE=EXPLORE: Propose 1 fresh, orthogonal hypothesis per category (analyst, fundamental, model, news, option) using DIFFERENT fields than recent runs."
    )

    prompt = f"""You are a senior WorldQuant BRAIN quantitative researcher.
{research_ctx}

Available MATRIX fields by category (USA TOP3000 Delay 1):
{json.dumps(fields, indent=1)}

Allowed ops: ts_backfill(x,d), ts_zscore(x,d), ts_rank(x,d), ts_mean(x,d), ts_std_dev(x,d), ts_delta(x,d), ts_sum(x,d), ts_decay_linear(x,d), ts_corr(x,y,d), ts_regression(y,x,d,rettype=0), ts_arg_max(x,d), ts_arg_min(x,d), signed_power(x,p), rank(x), group_neutralize(x,g), group_rank(x,g), group_zscore(x,g), bucket(x, range="0.1,1,0.2"), scale(x), winsorize(x, std=2.5), trade_when(c,x,-1), multiply, vec_avg, vec_sum, +, -, *, /.
DIVERSITY MANDATE:
- Do NOT keep repeating `ts_rank(A) * ts_rank(B)` under `bucket(rank(cap))` + `SUBINDUSTRY` (that crushes Returns to 3-5%!).
- Actively use the diverse archetypes from the Research Playbook: `group_rank(..., subindustry)`, `rank(A) - rank(B)` spreads, `ts_corr(...)`, `ts_regression(..., rettype=0)`, `signed_power(..., 1.5)`, `ts_zscore(...)`, and `trade_when(...)`.
STRICT SYNTAX:
- Use ONLY exact field IDs listed in Available MATRIX fields above—NEVER invent field names (like anl4_afv4_*).
- Vector fields (`nws12_afterhsz_sl`, `scl12_alltype_buzzvec`) MUST be wrapped in `vec_avg(...)` or `vec_sum(...)` before `ts_backfill`/`ts_rank`.
- ts_rank(x, d), ts_zscore(x, d), group_neutralize(x, g), group_rank(x, g) take ONLY 2 arguments.
- winsorize(x, std=2.5) MUST use std=2.5.
- NEVER use: vector_neut, ts_decay_exp_window, adv5, net_income.

{focus_block}

Recent runs (do NOT repeat exact combinations):
{json.dumps(recent[-8:], indent=1)}

{extra_hint}

Return ONLY a JSON array of {batch_size} objects with keys:
"diagnosis" (short 1-line quant reasoning for why this change/hypothesis will work),
"thesis", "expression", "neutralization" (SUBINDUSTRY|INDUSTRY|SECTOR|MARKET), "decay" (int), "truncation" (float 0.02..0.08), "nan_handling" ("ON"|"OFF")."""

    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temp,
        max_tokens=4500,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    raw = (resp.choices[0].message.content or "").strip()
    start, end = raw.find("["), raw.rfind("]")
    if start == -1 or end == -1:
        print(f"Batch parse warning ({mode}): {raw[:180]}")
        return []
    try:
        return json.loads(raw[start : end + 1])
    except Exception as exc:
        print(f"JSON decode warning: {exc}")
        return []


def log_result(res: dict[str, Any]) -> None:
    file_exists = RUNS_CSV.exists()
    cols = ["alpha_id", "status", "sharpe", "fitness", "turnover", "returns", "drawdown", "margin", "self_corr", "neutralization", "decay", "truncation", "thesis", "expression", "error"]
    with RUNS_CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if not file_exists:
            w.writeheader()
        w.writerow({k: res.get(k, "") for k in cols})

    checks = res.get("checks") or {}
    if checks and all(v == "PASS" for v in checks.values()):
        with WINNERS_MD.open("a", encoding="utf-8") as f:
            f.write(
                f"### {res.get('alpha_id')} — Sharpe {res.get('sharpe')} | Fitness {res.get('fitness')} | "
                f"Turnover {res.get('turnover')} | Self-Corr {res.get('self_corr')}\n"
                f"- **Diagnosis:** {res.get('diagnosis')}\n"
                f"- **Thesis:** {res.get('thesis')}\n"
                f"- **Settings:** `{res.get('neutralization')}` / Decay `{res.get('decay')}` / Trunc `{res.get('truncation')}`\n"
                f"- **Expression:** `{res.get('expression')}`\n\n"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Focused WorldQuant BRAIN Quant Researcher & Improviser (never submits).")
    parser.add_argument("--max-sims", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--refresh-fields", action="store_true")
    args = parser.parse_args()

    client = OpenAI(base_url=NVIDIA_BASE_URL, api_key=resolve_nvidia_key())
    sess = authenticate_brain()
    fields = fetch_fields(sess, refresh=args.refresh_fields)
    research_ctx = load_research_context()
    print(f"Loaded {len(fields)} field categories + research playbook/catalog.")

    seen_keys: set[tuple[str, str, int]] = set()
    recent: list[dict[str, Any]] = []
    candidates: list[dict[str, Any]] = []

    if RUNS_CSV.exists():
        with RUNS_CSV.open("r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                seen_keys.add((row.get("expression", "").strip(), row.get("neutralization", "").upper(), int(float(row.get("decay") or 0))))
                if row.get("status") == "COMPLETE" and row.get("sharpe"):
                    s = float(row["sharpe"])
                    fit = float(row["fitness"] or 0)
                    item = {
                        "alpha_id": row.get("alpha_id"),
                        "expression": row.get("expression"),
                        "neutralization": row.get("neutralization"),
                        "decay": row.get("decay"),
                        "truncation": row.get("truncation"),
                        "sharpe": s,
                        "fitness": fit,
                        "turnover": float(row["turnover"] or 0),
                    }
                    recent.append(item)
                    if abs(s) >= 1.2 and fit < 1.0:
                        candidates.append(item)

    candidates.sort(key=lambda x: abs(x["sharpe"]), reverse=True)
    candidates = candidates[:3]
    total_run = 0
    retry_streak = 0

    while total_run < args.max_sims:
        n = min(args.batch_size, args.max_sims - total_run)
        temp = min(0.9, 0.45 + 0.1 * retry_streak)
        hint = "Pick completely different fields and parameters than recent runs." if retry_streak > 0 else ""
        specs = propose_batch(client, args.model, research_ctx, fields, candidates, recent, n, temp=temp, extra_hint=hint)
        specs = [
            s for s in specs
            if (s.get("expression", "").strip(), str(s.get("neutralization", "")).upper(), int(s.get("decay", 15))) not in seen_keys
        ]
        if not specs:
            retry_streak += 1
            if retry_streak >= 2 and candidates:
                candidates = []  # rotate back to fresh exploration if improvising stalls
            print(f"Empty/duplicate batch; retrying (temp={temp:.2f})...")
            time.sleep(2)
            continue
        retry_streak = 0
        for s in specs:
            seen_keys.add((s.get("expression", "").strip(), str(s.get("neutralization", "")).upper(), int(s.get("decay", 15))))
            print(f" -> Thesis: {s.get('thesis')} | Fix: {s.get('diagnosis')}")

        new_candidates = []
        with ThreadPoolExecutor(max_workers=3) as pool:
            futs = [pool.submit(simulate_one, sess, s) for s in specs]
            for fut in as_completed(futs):
                res = fut.result()
                total_run += 1
                recent.append(res)
                log_result(res)
                print(
                    f"[{total_run}/{args.max_sims}] {res.get('alpha_id') or res.get('status')} | "
                    f"Sharpe={res.get('sharpe')} Fit={res.get('fitness')} TO={res.get('turnover')} "
                    f"SubUniv={(res.get('checks') or {}).get('LOW_SUB_UNIVERSE_SHARPE')} "
                    f"SC={res.get('self_corr')} {res.get('error', '')[:60]}"
                )
                if res.get("status") == "AUTH_EXPIRED":
                    print("BRAIN session expired (401). Cleared brain_cookies.json — re-run to re-authenticate.")
                    return
                checks = res.get("checks") or {}
                passed_all = bool(checks) and all(v == "PASS" for v in checks.values())
                if (
                    res.get("status") == "COMPLETE"
                    and not passed_all
                    and abs(res.get("sharpe") or 0) >= 1.0
                    and checks.get("CONCENTRATED_WEIGHT") == "PASS"
                ):
                    new_candidates.append(res)

        if new_candidates:
            new_candidates.sort(key=lambda x: abs(x.get("sharpe") or 0), reverse=True)
            best = new_candidates[0]
            # Deterministic quant sweep on any |Sharpe| >= 1.20 hit before asking LLM
            if abs(best.get("sharpe") or 0) >= 1.20 and total_run + 3 <= args.max_sims:
                b_expr = best["expression"].strip()
                if (best.get("sharpe") or 0) < 0 and not b_expr.startswith("-1 *"):
                    b_expr = f"-1 * ({b_expr})"
                b_to = best.get("turnover") or 0.2
                b_decay = int(best.get("decay") or 15)
                sweep_decay = min(60, max(25, b_decay + 15)) if b_to > 0.22 else max(4, b_decay - 8)
                base_spec = {
                    "expression": b_expr,
                    "truncation": best.get("truncation", 0.05),
                    "thesis": best.get("thesis", ""),
                }
                sweep_specs = [
                    {**base_spec, "neutralization": "MARKET", "decay": sweep_decay, "diagnosis": "Auto-sweep: Market neut + Decay adjust"},
                    {**base_spec, "neutralization": "INDUSTRY", "decay": sweep_decay, "diagnosis": "Auto-sweep: Industry neut + Decay adjust"},
                    {**base_spec, "neutralization": "SUBINDUSTRY", "decay": max(4, sweep_decay), "truncation": 0.04, "diagnosis": "Auto-sweep: Subindustry + Trunc 0.04"},
                ]
                sweep_specs = [
                    s for s in sweep_specs
                    if (s["expression"], s["neutralization"], int(s["decay"])) not in seen_keys
                ]
                if sweep_specs:
                    print(f" -> Auto-sweeping top hit {best.get('alpha_id')} (S={best.get('sharpe')}) across Neutralization/Decay...")
                    for s in sweep_specs:
                        seen_keys.add((s["expression"], s["neutralization"], int(s["decay"])))
                    with ThreadPoolExecutor(max_workers=3) as pool:
                        for fut in as_completed([pool.submit(simulate_one, sess, s) for s in sweep_specs]):
                            res = fut.result()
                            total_run += 1
                            recent.append(res)
                            log_result(res)
                            print(
                                f"[{total_run}/{args.max_sims}] {res.get('alpha_id') or res.get('status')} | "
                                f"Sharpe={res.get('sharpe')} Fit={res.get('fitness')} TO={res.get('turnover')} "
                                f"SubUniv={(res.get('checks') or {}).get('LOW_SUB_UNIVERSE_SHARPE')} "
                                f"SC={res.get('self_corr')} {res.get('error', '')[:60]}"
                            )
            candidates = new_candidates[:2]
        else:
            candidates = []

    print(f"\nDone ({total_run} simulations). Logs: {RUNS_CSV} | Winners: {WINNERS_MD}")


if __name__ == "__main__":
    main()
