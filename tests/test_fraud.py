import unittest
from fraud_engine import SentinelEngine

class TestSentinel(unittest.TestCase):
    def test_high_risk_block(self):
        eng = SentinelEngine(db_path=":memory:")
        res = eng.evaluate(amount=9000, hour=2, distance_km=1200, is_foreign=1)
        self.assertEqual(res["decision"], "BLOCK")

if __name__ == "__main__":
    unittest.main()
