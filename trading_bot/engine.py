from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import random

from trading_bot.indicators import atr, bollinger_bands, ema, macd, rsi


@dataclass
class StrategyConfig:
    risk_per_trade: float = 0.01
    stop_loss_atr: float = 1.8
    take_profit_rr: float = 2.2
    daily_max_loss_pct: float = 0.04
    symbol: str = "BTC_KRW"


class TradingEngine:
    def __init__(self, seed: int = 2026) -> None:
        self.random = random.Random(seed)
        self.config = StrategyConfig()
        self.balance_krw = 10_000_000.0
        self.equity = self.balance_krw
        self.daily_pnl = 0.0
        self.position_size = 0.0
        self.position_entry = 0.0
        self.mode = "paper"
        self.candles = self._seed_candles()
        self.trades: list[dict] = []

    def _seed_candles(self) -> list[dict]:
        candles = []
        price = 95_000_000.0
        for i in range(180):
            drift = self.random.uniform(-0.004, 0.004)
            close = price * (1 + drift)
            high = max(price, close) * (1 + self.random.uniform(0.0002, 0.0025))
            low = min(price, close) * (1 - self.random.uniform(0.0002, 0.0025))
            candles.append({"t": i, "open": price, "high": high, "low": low, "close": close, "volume": self.random.uniform(8, 30)})
            price = close
        return candles

    def tick(self) -> None:
        last = self.candles[-1]
        base = last["close"]
        shock = self.random.gauss(0, 0.0018)
        close = max(base * (1 + shock), 1)
        high = max(base, close) * (1 + abs(self.random.gauss(0, 0.0009)))
        low = min(base, close) * (1 - abs(self.random.gauss(0, 0.0009)))
        candle = {
            "t": last["t"] + 1,
            "open": base,
            "high": high,
            "low": low,
            "close": close,
            "volume": max(1, self.random.gauss(16, 4)),
        }
        self.candles.append(candle)
        if len(self.candles) > 400:
            self.candles = self.candles[-400:]
        self._maybe_trade()

    def _indicators(self) -> dict:
        closes = [c["close"] for c in self.candles]
        highs = [c["high"] for c in self.candles]
        lows = [c["low"] for c in self.candles]
        ema9 = ema(closes, 9)
        ema21 = ema(closes, 21)
        rs = rsi(closes, 14)
        mc = macd(closes)
        bb = bollinger_bands(closes)
        at = atr(highs, lows, closes)
        return {
            "ema9": ema9,
            "ema21": ema21,
            "rsi14": rs,
            "macd": mc,
            "bb": bb,
            "atr14": at,
        }

    def _risk_off(self) -> bool:
        return self.daily_pnl <= -self.equity * self.config.daily_max_loss_pct

    def _signal(self, inds: dict) -> tuple[str, str]:
        close = self.candles[-1]["close"]
        ema9 = inds["ema9"][-1]
        ema21 = inds["ema21"][-1]
        rs = inds["rsi14"][-1]
        macd_hist = inds["macd"]["histogram"][-1]
        bb_lower = inds["bb"]["lower"][-1]
        bb_upper = inds["bb"]["upper"][-1]

        if self._risk_off():
            return "hold", "daily max loss reached"

        if ema9 > ema21 and 45 < rs < 72 and macd_hist > 0 and close > bb_lower:
            return "buy", "trend up + momentum confirmed"
        if ema9 < ema21 and (rs > 75 or close >= bb_upper):
            return "sell", "trend down or overbought"
        return "hold", "no edge"

    def _position_qty(self, price: float, atr_val: float) -> float:
        risk_budget = self.equity * self.config.risk_per_trade
        stop_distance = max(atr_val * self.config.stop_loss_atr, price * 0.002)
        return max(risk_budget / stop_distance, 0)

    def _maybe_trade(self) -> None:
        inds = self._indicators()
        action, reason = self._signal(inds)
        px = self.candles[-1]["close"]
        atr_val = max(inds["atr14"][-1], px * 0.001)

        if action == "buy" and self.position_size <= 0:
            qty = self._position_qty(px, atr_val)
            self.position_size = qty
            self.position_entry = px
            self.trades.append(self._trade_event("BUY", px, qty, reason))

        elif action == "sell" and self.position_size > 0:
            pnl = (px - self.position_entry) * self.position_size
            self.balance_krw += pnl
            self.daily_pnl += pnl
            self.equity = self.balance_krw
            self.trades.append(self._trade_event("SELL", px, self.position_size, reason, pnl))
            self.position_size = 0
            self.position_entry = 0

    def _trade_event(self, side: str, price: float, qty: float, reason: str, pnl: float = 0.0) -> dict:
        return {
            "time": datetime.now(timezone.utc).isoformat(),
            "symbol": self.config.symbol,
            "side": side,
            "price": round(price, 2),
            "qty": round(qty, 6),
            "pnl": round(pnl, 2),
            "reason": reason,
        }

    def market_payload(self) -> dict:
        self.tick()
        inds = self._indicators()
        action, reason = self._signal(inds)
        closes = [c["close"] for c in self.candles][-120:]
        return {
            "symbol": self.config.symbol,
            "mode": self.mode,
            "candles": self.candles[-120:],
            "close": closes[-1],
            "change_pct": ((closes[-1] / closes[-2]) - 1) * 100 if len(closes) >= 2 else 0,
            "signal": action,
            "reason": reason,
            "indicators": {
                "ema9": inds["ema9"][-1],
                "ema21": inds["ema21"][-1],
                "rsi14": inds["rsi14"][-1],
                "macd_hist": inds["macd"]["histogram"][-1],
                "bb_upper": inds["bb"]["upper"][-1],
                "bb_lower": inds["bb"]["lower"][-1],
                "atr14": inds["atr14"][-1],
            },
            "account": {
                "balance_krw": self.balance_krw,
                "equity": self.equity,
                "daily_pnl": self.daily_pnl,
                "position_size": self.position_size,
                "position_entry": self.position_entry,
            },
            "trades": self.trades[-20:],
        }

    def update_settings(self, payload: dict) -> dict:
        for key in ["risk_per_trade", "stop_loss_atr", "take_profit_rr", "daily_max_loss_pct", "symbol"]:
            if key in payload:
                setattr(self.config, key, payload[key])
        return asdict(self.config)

    def status_payload(self) -> dict:
        return {
            "ok": True,
            "mode": self.mode,
            "symbol": self.config.symbol,
            "trade_count": len(self.trades),
            "config": asdict(self.config),
        }
