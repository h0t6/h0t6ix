import unittest

from trading_bot.engine import TradingEngine


class EngineTests(unittest.TestCase):
    def test_status_payload(self):
        engine = TradingEngine(seed=1)
        status = engine.status_payload()
        self.assertTrue(status["ok"])
        self.assertIn("config", status)

    def test_market_payload_keys(self):
        engine = TradingEngine(seed=1)
        market = engine.market_payload()
        for key in ["symbol", "candles", "signal", "indicators", "account", "trades"]:
            self.assertIn(key, market)


if __name__ == '__main__':
    unittest.main()
