import argparse
import csv
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

from alpha_ladder import PRESETS
from brain_miner import BRAIN_API, RUNS_CSV, log_result, simulate_one

DEFAULT_TARGETS = [
    "m51_idio_90",
    "m51_beta_60",
    "m51_idio_risk",
    "pv13_cust_mom",
    "nws18_earn_sent",
    "opt9_call_be20",
    "nws18_comp_sent",
    "m51_sys_risk",
    "opt9_fwd30",
]

READY_MD = Path(__file__).resolve().parent.parent / "05-worldquant" / "alphas" / "ready_for_tomorrow.md"
CI_DONE_FILE = Path(__file__).resolve().parent.parent / "05-worldquant" / "alphas" / "ci_completed_keys.txt"


def headless_auth() -> requests.Session:
    email = os.environ.get("BRAIN_EMAIL", "").strip()
    password = os.environ.get("BRAIN_PASSWORD", "").strip()
    if not email or not password:
        raise RuntimeError("Missing BRAIN_EMAIL or BRAIN_PASSWORD environment variables.")
    sess = requests.Session()
    sess.auth = (email, password)
    resp = sess.post(f"{BRAIN_API}/authentication", timeout=30)
    if resp.status_code == 201 and "Location" in resp.headers:
        raise RuntimeError(
            "BRAIN requested interactive biometric/CAPTCHA verification. "
            "Log in once from your browser or wait and re-run."
        )
    if resp.status_code not in (200, 201):
        raise RuntimeError(f"BRAIN auth failed ({resp.status_code}): {resp.text[:300]}")
    print("Authenticated with WorldQuant BRAIN (headless CI).", flush=True)
    return sess


def load_completed_keys() -> set[tuple[str, str, int]]:
    keys: set[tuple[str, str, int]] = set()
    if not RUNS_CSV.exists():
        return keys
    with RUNS_CSV.open("r", encoding="utf-8", errors="ignore", newline="") as f:
        for row in csv.DictReader(f):
            if (row.get("status") or "").strip() != "COMPLETE":
                continue
            expr = (row.get("expression") or "").strip()
            neut = (row.get("neutralization") or "").strip().upper()
            try:
                dec = int(float(row.get("decay") or 0))
            except ValueError:
                dec = 0
            if expr and neut:
                keys.add((expr, neut, dec))
    if CI_DONE_FILE.exists():
        for line in CI_DONE_FILE.read_text(encoding="utf-8").splitlines():
            parts = line.split("\t")
            if len(parts) == 3:
                keys.add((parts[0], parts[1], int(parts[2])))
    return keys


def save_completed_key(expr: str, neut: str, dec: int) -> None:
    CI_DONE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with CI_DONE_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{expr.strip()}\t{neut.upper()}\t{int(dec)}\n")


def check_alpha_readonly(sess: requests.Session, alpha_id: str) -> tuple[bool, float | None, str]:
    url = f"{BRAIN_API}/alphas/{alpha_id}/check"
    r = sess.get(url, timeout=30)
    for _ in range(30):
        ra = r.headers.get("Retry-After")
        if not ra:
            break
        time.sleep(max(float(ra), 1.0))
        r = sess.get(url, timeout=30)
    if r.status_code != 200:
        return False, None, f"HTTP {r.status_code}"
    try:
        checks = r.json().get("is", {}).get("checks", [])
    except Exception:
        return False, None, "Invalid JSON"
    fails = [f"{c.get('name')}={c.get('value')}" for c in checks if c.get("result") != "PASS"]
    sc = next((c.get("value") for c in checks if c.get("name") == "SELF_CORRELATION"), None)
    return (len(fails) == 0 and len(checks) > 0), sc, ", ".join(fails)


def append_ready_alphas(new_hits: list[dict]) -> None:
    if not new_hits:
        return
    READY_MD.parent.mkdir(parents=True, exist_ok=True)
    existing = READY_MD.read_text(encoding="utf-8") if READY_MD.exists() else ""
    existing_ids = set(re.findall(r"`([A-Za-z0-9]{8})`", existing))
    to_add = [h for h in new_hits if h["alpha_id"] not in existing_ids]
    if not to_add:
        return
    lines = []
    if "| Alpha ID |" not in existing:
        lines.append("\n## Auto-Discovered Alphas (Read-Only `/check` Passed, NOT Submitted)\n")
        lines.append("| Alpha ID | Sharpe | Fitness | SC | Target | Thesis |")
        lines.append("|---|---|---|---|---|---|")
    for h in to_add:
        lines.append(
            f"| `{h['alpha_id']}` | {h['sharpe']:.2f} | {h['fitness']:.2f} | {h['sc']} | `{h['target']}` | {h['thesis']} |"
        )
    with READY_MD.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--targets", nargs="+", default=DEFAULT_TARGETS)
    parser.add_argument("--per-target", type=int, default=50)
    parser.add_argument("--max-minutes", type=int, default=50)
    args = parser.parse_args()

    deadline = time.time() + args.max_minutes * 60
    seen = load_completed_keys()
    queue = []
    for t in args.targets:
        if t not in PRESETS:
            continue
        for sp in PRESETS[t]()[: args.per_target]:
            key = (sp["expression"].strip(), sp["neutralization"].upper(), int(sp["decay"]))
            if key not in seen:
                seen.add(key)
                queue.append(sp)

    print(f"CI Queue: {len(queue)} uncompleted specs across {len(args.targets)} targets (max {args.max_minutes}m).", flush=True)
    if not queue:
        print("Nothing left to simulate in current target list.", flush=True)
        return

    sess = headless_auth()
    auth_retries = 0
    ready_hits = []

    idx = 0
    while idx < len(queue) and time.time() < deadline:
        batch = queue[idx : idx + 3]
        idx += len(batch)
        with ThreadPoolExecutor(max_workers=3) as pool:
            futs = [pool.submit(simulate_one, sess, sp) for sp in batch]
            need_reauth = False
            for fut in as_completed(futs):
                res = fut.result()
                log_result(res)
                st = res.get("status")
                if st == "AUTH_EXPIRED":
                    need_reauth = True
                    continue
                aid = res.get("alpha_id") or "-"
                sh = res.get("sharpe")
                fit = res.get("fitness")
                print(f"[{idx}/{len(queue)}] [{res.get('target')}] {aid} | {st} | S={sh} F={fit}", flush=True)
                if st == "COMPLETE" and aid != "-":
                    save_completed_key(res.get("expression", ""), res.get("neutralization", ""), int(res.get("decay") or 0))
                    try:
                        sh_f, fit_f = float(sh or 0), float(fit or 0)
                    except ValueError:
                        continue
                    if sh_f >= 1.25 and fit_f >= 1.0:
                        ok, sc, fail_str = check_alpha_readonly(sess, aid)
                        print(f"  -> /check {aid}: ok={ok} SC={sc} {fail_str}", flush=True)
                        if ok:
                            ready_hits.append({
                                "alpha_id": aid,
                                "sharpe": sh_f,
                                "fitness": fit_f,
                                "sc": sc,
                                "target": res.get("target", ""),
                                "thesis": res.get("thesis", ""),
                            })
            if need_reauth:
                auth_retries += 1
                if auth_retries > 3:
                    print("Too many auth retries, stopping cleanly.", flush=True)
                    break
                print("Session expired (401), re-authenticating...", flush=True)
                sess = headless_auth()

    append_ready_alphas(ready_hits)
    print(f"CI run finished. New /check-passing alphas saved: {len(ready_hits)}", flush=True)


if __name__ == "__main__":
    main()
