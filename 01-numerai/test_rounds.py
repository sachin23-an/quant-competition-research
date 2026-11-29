import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from numerapi import NumerAPI

load_dotenv("D:/Projects/Quant/quant-competition-research/.env")
pub = os.getenv("NUMERAI_PUBLIC_ID")
sec = os.getenv("NUMERAI_SECRET_KEY")

napi = NumerAPI(public_id=pub, secret_key=sec)

query = """
query {
  rounds(tournament: 8, limit: 5) {
    number
    openTime
    closeTime
    resolveTime
  }
}
"""
rounds = napi.raw_query(query).get("data", {}).get("rounds", [])
print("Current UTC:", datetime.now(timezone.utc).isoformat())
print("Check new round (hours=1):", napi.check_new_round(hours=1))
print("Check new round (hours=2):", napi.check_new_round(hours=2))
print("Check new round (hours=24):", napi.check_new_round(hours=24))
for r in rounds:
    print(r)
