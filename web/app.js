const f = (n) => Number(n).toLocaleString('ko-KR', { maximumFractionDigits: 2 });

async function fetchStatus() {
  const res = await fetch('/api/status');
  const data = await res.json();
  document.getElementById('health').textContent = data.ok ? `정상 | ${data.mode}` : '오류';
}

function drawChart(candles) {
  const canvas = document.getElementById('priceChart');
  const ctx = canvas.getContext('2d');
  const closes = candles.map(c => c.close);
  const min = Math.min(...closes);
  const max = Math.max(...closes);
  const pad = 20;
  ctx.clearRect(0,0,canvas.width,canvas.height);
  ctx.strokeStyle = '#4f80ff';
  ctx.lineWidth = 2;
  ctx.beginPath();
  closes.forEach((v, i) => {
    const x = (i / (closes.length - 1)) * (canvas.width - pad * 2) + pad;
    const y = canvas.height - ((v - min) / (max - min || 1)) * (canvas.height - pad * 2) - pad;
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  });
  ctx.stroke();
}

function renderTrades(trades) {
  const tbody = document.getElementById('trades');
  tbody.innerHTML = '';
  trades.slice().reverse().forEach(t => {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${t.time}</td><td>${t.symbol}</td><td class="${t.side === 'BUY' ? 'buy' : 'sell'}">${t.side}</td><td>${f(t.price)}</td><td>${f(t.qty)}</td><td>${f(t.pnl)}</td><td>${t.reason}</td>`;
    tbody.appendChild(tr);
  });
}

async function refresh() {
  const res = await fetch('/api/market');
  const data = await res.json();

  document.getElementById('price').textContent = `${f(data.close)} KRW`;
  document.getElementById('change').textContent = `${data.change_pct.toFixed(3)}%`;
  document.getElementById('signal').textContent = data.signal.toUpperCase();
  document.getElementById('pnl').textContent = `${f(data.account.daily_pnl)} KRW`;
  document.getElementById('reason').textContent = `시그널 근거: ${data.reason}`;

  const indicators = data.indicators;
  document.getElementById('indicators').innerHTML = `
    <li>EMA(9): ${f(indicators.ema9)}</li>
    <li>EMA(21): ${f(indicators.ema21)}</li>
    <li>RSI(14): ${f(indicators.rsi14)}</li>
    <li>MACD Histogram: ${f(indicators.macd_hist)}</li>
    <li>Bollinger Upper: ${f(indicators.bb_upper)}</li>
    <li>Bollinger Lower: ${f(indicators.bb_lower)}</li>
    <li>ATR(14): ${f(indicators.atr14)}</li>
  `;

  drawChart(data.candles);
  renderTrades(data.trades);
}

document.getElementById('settingsForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const formData = new FormData(e.target);
  const payload = Object.fromEntries(formData.entries());
  ['risk_per_trade','stop_loss_atr','take_profit_rr','daily_max_loss_pct'].forEach(k => payload[k] = Number(payload[k]));

  const res = await fetch('/api/settings', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  document.getElementById('settingsResult').textContent = data.ok ? '설정 적용 완료' : '설정 적용 실패';
});

fetchStatus();
refresh();
setInterval(refresh, 2500);
