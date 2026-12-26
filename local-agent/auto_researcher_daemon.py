import argparse
import os
import time
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

from alpha_ladder import PRESETS
from auto_researcher_ci import (
    DEFAULT_TARGETS,
    append_ready_alphas,
    check_alpha_readonly,
    headless_auth,
    load_completed_keys,
    save_completed_key,
)
from brain_miner import log_result, simulate_one


def notify_telegram(msg: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": chat_id, "text": msg}).encode("utf-8")
        urllib.request.urlopen(url, data=data, timeout=10)
    except Exception as exc:
        print(f"Telegram notify failed: {exc}", flush=True)


def run_cycle(targets: list[str], per_target: int) -> int:
    seen = load_completed_keys()
    queue = []
    for t in targets:
        if t not in PRESETS:
            continue
        for sp in PRESETS[t]()[:per_target]:
            key = (sp["expression"].strip(), sp["neutralization"].upper(), int(sp["decay"]))
            if key not in seen:
                seen.add(key)
                queue.append(sp)

    if not queue:
        print("All targets in queue already completed. Sleeping until next cycle.", flush=True)
        return 0

    print(f"Daemon Cycle: {len(queue)} uncompleted specs across {len(targets)} targets.", flush=True)
    sess = headless_auth()
    auth_retries = 0
    ready_hits = []

    idx = 0
    while idx < len(queue):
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
                            hit = {
                                "alpha_id": aid,
                                "sharpe": sh_f,
                                "fitness": fit_f,
                                "sc": sc,
                                "target": res.get("target", ""),
                                "thesis": res.get("thesis", ""),
                            }
                            ready_hits.append(hit)
                            notify_telegram(f"New BRAIN Alpha Ready: {aid} ({hit['target']}) S={sh_f:.2f} F={fit_f:.2f} SC={sc}")
            if need_reauth:
                auth_retries += 1
                if auth_retries > 5:
                    raise RuntimeError("Too many 401 re-auth attempts in one cycle; backing off.")
                print("Session expired (401), re-authenticating...", flush=True)
                time.sleep(10)
                sess = headless_auth()

    append_ready_alphas(ready_hits)
    print(f"Cycle complete. New /check-passing alphas saved: {len(ready_hits)}", flush=True)
    return len(ready_hits)


def main() -> None:
    parser = argparse.ArgumentParser(description="24x7 Oracle Cloud BRAIN Auto-Researcher Daemon")
    parser.add_argument("--targets", nargs="+", default=DEFAULT_TARGETS)
    parser.add_argument("--per-target", type=int, default=50)
    parser.add_argument("--sleep-seconds", type=int, default=600)
    args = parser.parse_args()

    while True:
        try:
            run_cycle(args.targets, args.per_target)
        except Exception as exc:
            print(f"Daemon error (will retry after backoff): {exc}", flush=True)
            notify_telegram(f"BRAIN Daemon paused/retrying: {exc}")
            time.sleep(max(args.sleep_seconds, 900))
            continue
        time.sleep(args.sleep_seconds)


if __name__ == "__main__":
    main()
