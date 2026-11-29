import os
from dotenv import load_dotenv
from numerapi import NumerAPI

load_dotenv("D:/Projects/Quant/quant-competition-research/.env")
pub = os.getenv("NUMERAI_PUBLIC_ID")
sec = os.getenv("NUMERAI_SECRET_KEY")

napi = NumerAPI(public_id=pub, secret_key=sec)
model_id = "d8184e3c-2526-40c4-b510-8e1c1aab64cc"

print("Current round:", napi.get_current_round())
try:
    print("Submission IDs via API:", napi.submission_ids(model_id=model_id))
except Exception as e:
    print("Error getting submission_ids:", e)

query = """
query {
  rounds(tournament: 8, limit: 3) {
    number
    openTime
    closeTime
    resolveTime
  }
}
"""
rounds = napi.raw_query(query).get("data", {}).get("rounds", [])
for r in rounds:
    print(r)
