import unittest

from trading_bot.indicators import atr, bollinger_bands, ema, macd, rsi


class IndicatorTests(unittest.TestCase):
    def test_ema_length(self):
        values = [1, 2, 3, 4, 5]
        self.assertEqual(len(ema(values, 3)), len(values))

    def test_rsi_bounds(self):
        values = [100 + i for i in range(30)]
        out = rsi(values)
        self.assertEqual(len(out), len(values))
        self.assertTrue(all(0 <= x <= 100 for x in out))

    def test_macd_shape(self):
        values = [100 + (i * 0.5) for i in range(60)]
        out = macd(values)
        self.assertEqual(len(out["macd"]), len(values))
        self.assertEqual(len(out["signal"]), len(values))
        self.assertEqual(len(out["histogram"]), len(values))

    def test_bollinger_shape(self):
        values = [100 + i for i in range(25)]
        out = bollinger_bands(values)
        self.assertEqual(len(out["upper"]), len(values))

    def test_atr_shape(self):
        highs = [10, 12, 11, 13]
        lows = [9, 10, 10, 11]
        closes = [9.5, 11.5, 10.8, 12.6]
        out = atr(highs, lows, closes)
        self.assertEqual(len(out), len(closes))


if __name__ == '__main__':
    unittest.main()
