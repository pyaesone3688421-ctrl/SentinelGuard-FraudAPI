import sqlite3
import torch
import torch.nn as nn

class FraudClassifier(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(4, 16), nn.ReLU(), nn.Linear(16, 1))

    def forward(self, x):
        return self.net(x)

class SentinelEngine:
    def __init__(self, db_path="fraud_audit.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.model = FraudClassifier()
        self._train_default()
        self._init_db()

    def _init_db(self):
        self.conn.execute("CREATE TABLE IF NOT EXISTS audits (id INTEGER PRIMARY KEY, amount REAL, risk REAL, decision TEXT)")
        self.conn.commit()

    def _train_default(self):
        torch.manual_seed(42)
        X = torch.tensor([[50, 14, 5, 0], [120, 11, 10, 0], [5000, 2, 900, 1], [8000, 3, 1500, 1]], dtype=torch.float32)
        X[:, 0] /= 5000.0
        X[:, 1] /= 24.0
        X[:, 2] /= 1000.0
        y = torch.tensor([[0.0], [0.0], [1.0], [1.0]])
        opt = torch.optim.Adam(self.model.parameters(), lr=0.05)
        loss_fn = nn.BCEWithLogitsLoss()
        for _ in range(120):
            opt.zero_grad()
            loss = loss_fn(self.model(X), y)
            loss.backward()
            opt.step()
        self.model.eval()

    def evaluate(self, amount: float, hour: int, distance_km: float, is_foreign: int) -> dict:
        x = torch.tensor([[amount / 5000.0, hour / 24.0, distance_km / 1000.0, float(is_foreign)]], dtype=torch.float32)
        with torch.no_grad():
            prob = round(float(torch.sigmoid(self.model(x)).item()) * 100, 1)
        decision = "BLOCK" if prob >= 75 else ("REVIEW" if prob >= 40 else "APPROVE")
        self.conn.execute("INSERT INTO audits (amount, risk, decision) VALUES (?, ?, ?)", (amount, prob, decision))
        self.conn.commit()
        return {"risk_score": prob, "decision": decision}
