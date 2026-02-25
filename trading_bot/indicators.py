from __future__ import annotations

from statistics import mean, pstdev


def ema(values: list[float], period: int) -> list[float]:
    if period <= 0:
        raise ValueError("period must be > 0")
    if not values:
        return []
    alpha = 2 / (period + 1)
    out: list[float] = [values[0]]
    for value in values[1:]:
        out.append(alpha * value + (1 - alpha) * out[-1])
    return out


def rsi(closes: list[float], period: int = 14) -> list[float]:
    if len(closes) < 2:
        return [50.0 for _ in closes]
    gains: list[float] = []
    losses: list[float] = []
    rsis: list[float] = [50.0]

    for i in range(1, len(closes)):
        delta = closes[i] - closes[i - 1]
        gains.append(max(delta, 0.0))
        losses.append(abs(min(delta, 0.0)))

        window_gains = gains[max(0, len(gains) - period) :]
        window_losses = losses[max(0, len(losses) - period) :]
        avg_gain = mean(window_gains) if window_gains else 0.0
        avg_loss = mean(window_losses) if window_losses else 0.0

        if avg_loss == 0:
            rsis.append(100.0 if avg_gain > 0 else 50.0)
            continue
        rs = avg_gain / avg_loss
        rsis.append(100 - (100 / (1 + rs)))
    return rsis


def macd(closes: list[float], fast: int = 12, slow: int = 26, signal: int = 9) -> dict[str, list[float]]:
    fast_ema = ema(closes, fast)
    slow_ema = ema(closes, slow)
    macd_line = [f - s for f, s in zip(fast_ema, slow_ema)]
    signal_line = ema(macd_line, signal) if macd_line else []
    hist = [m - s for m, s in zip(macd_line, signal_line)]
    return {"macd": macd_line, "signal": signal_line, "histogram": hist}


def bollinger_bands(closes: list[float], period: int = 20, std_mult: float = 2.0) -> dict[str, list[float]]:
    middle: list[float] = []
    upper: list[float] = []
    lower: list[float] = []
    for idx in range(len(closes)):
        window = closes[max(0, idx - period + 1) : idx + 1]
        m = mean(window)
        sd = pstdev(window) if len(window) > 1 else 0.0
        middle.append(m)
        upper.append(m + std_mult * sd)
        lower.append(m - std_mult * sd)
    return {"middle": middle, "upper": upper, "lower": lower}


def atr(highs: list[float], lows: list[float], closes: list[float], period: int = 14) -> list[float]:
    if not highs or not lows or not closes:
        return []
    tr_values: list[float] = []
    prev_close = closes[0]
    for h, l, c in zip(highs, lows, closes):
        tr = max(h - l, abs(h - prev_close), abs(l - prev_close))
        tr_values.append(tr)
        prev_close = c

    out: list[float] = []
    for i in range(len(tr_values)):
        window = tr_values[max(0, i - period + 1) : i + 1]
        out.append(mean(window))
    return out
