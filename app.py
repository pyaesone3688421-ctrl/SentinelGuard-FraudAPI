from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from fraud_engine import SentinelEngine

app = FastAPI(title="SentinelGuard Real-Time Fraud API")
engine = SentinelEngine()
API_SECRET = "sg-prod-key-2026"

class TxIn(BaseModel):
    amount: float
    hour: int
    distance_km: float
    is_foreign: int

@app.post("/v1/scan")
def scan_tx(tx: TxIn, x_api_key: str = Header(default="")):
    if x_api_key != API_SECRET:
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key")
    return engine.evaluate(tx.amount, tx.hour, tx.distance_km, tx.is_foreign)
