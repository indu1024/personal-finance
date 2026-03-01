#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bot.config.settings import load_config
from bot.data.loader import load_ohlcv_csv
from bot.utils.simulation import run_paper_session


HTML = """
<!doctype html>
<html>
  <head>
    <meta charset=\"utf-8\" />
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
    <title>Crypto ML Trading Bot Dashboard</title>
    <script src=\"https://cdn.jsdelivr.net/npm/chart.js\"></script>
    <style>
      body { font-family: Arial, sans-serif; margin: 0; background: #f5f7fb; color: #1f2937; }
      .wrap { max-width: 1100px; margin: 0 auto; padding: 20px; }
      .head { display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:16px; }
      .cards { display:grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap:10px; margin-bottom:14px; }
      .card { background:#fff; border-radius:10px; padding:12px; box-shadow:0 4px 16px rgba(0,0,0,.06); }
      .label { font-size:12px; color:#6b7280; }
      .value { font-size:20px; font-weight:700; margin-top:4px; }
      .grid { display:grid; grid-template-columns: 1.25fr 1fr; gap:12px; }
      .panel { background:#fff; border-radius:10px; padding:12px; box-shadow:0 4px 16px rgba(0,0,0,.06); }
      table { width:100%; border-collapse: collapse; font-size: 13px; }
      th, td { text-align:left; border-bottom:1px solid #e5e7eb; padding:6px; }
      .buy { color:#047857; font-weight:700; }
      .sell { color:#b91c1c; font-weight:700; }
      .halt { color:#92400e; font-weight:700; }
      button { background:#111827; color:#fff; border:none; padding:8px 12px; border-radius:8px; cursor:pointer; }
      @media (max-width: 900px) { .grid { grid-template-columns: 1fr; } }
    </style>
  </head>
  <body>
    <div class=\"wrap\">
      <div class=\"head\">
        <h2>Crypto ML Trading Bot Dashboard (Paper)</h2>
        <button id=\"refresh\">Refresh</button>
      </div>

      <div class=\"cards\">
        <div class=\"card\"><div class=\"label\">Model Accuracy</div><div class=\"value\" id=\"acc\">-</div></div>
        <div class=\"card\"><div class=\"label\">Starting Equity</div><div class=\"value\" id=\"start\">-</div></div>
        <div class=\"card\"><div class=\"label\">Ending Equity</div><div class=\"value\" id=\"end\">-</div></div>
        <div class=\"card\"><div class=\"label\">PnL %</div><div class=\"value\" id=\"pnl\">-</div></div>
        <div class=\"card\"><div class=\"label\">Trades</div><div class=\"value\" id=\"trades\">-</div></div>
        <div class=\"card\"><div class=\"label\">Fees Paid</div><div class=\"value\" id=\"fees\">-</div></div>
      </div>

      <div class=\"grid\">
        <div class=\"panel\">
          <h3>Equity Curve</h3>
          <canvas id=\"equityChart\" height=\"120\"></canvas>
        </div>
        <div class=\"panel\">
          <h3>Trade Log</h3>
          <div style=\"max-height: 360px; overflow:auto;\">
            <table>
              <thead><tr><th>Time</th><th>Action</th><th>Price</th><th>Confidence</th><th>Reason</th><th>Equity</th></tr></thead>
              <tbody id=\"rows\"></tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <script>
      let chart;

      const money = (v) => `$${Number(v).toFixed(2)}`;
      const pct = (v) => `${Number(v).toFixed(2)}%`;

      async function refresh() {
        const res = await fetch('/api/session');
        const data = await res.json();

        document.getElementById('acc').textContent = Number(data.training_accuracy).toFixed(4);
        document.getElementById('start').textContent = money(data.starting_equity);
        document.getElementById('end').textContent = money(data.ending_equity);
        document.getElementById('pnl').textContent = pct(data.pnl_pct);
        document.getElementById('trades').textContent = data.trades;
        document.getElementById('fees').textContent = money(data.fees_paid);

        const labels = data.equity_curve.map((p) => p.timestamp.slice(11, 16));
        const values = data.equity_curve.map((p) => p.equity);

        if (chart) chart.destroy();
        chart = new Chart(document.getElementById('equityChart'), {
          type: 'line',
          data: { labels, datasets: [{ label: 'Equity', data: values, borderColor: '#2563eb', fill: false, tension: 0.2 }] },
          options: { responsive: true, plugins: { legend: { display: true } }, scales: { y: { beginAtZero: false } } }
        });

        const rows = document.getElementById('rows');
        rows.innerHTML = '';
        for (const e of data.events) {
          const tr = document.createElement('tr');
          const cls = e.action === 'BUY' ? 'buy' : (e.action === 'SELL' ? 'sell' : 'halt');
          tr.innerHTML = `<td>${e.timestamp}</td><td class=\"${cls}\">${e.action}</td><td>${Number(e.price).toFixed(2)}</td><td>${e.confidence == null ? '-' : Number(e.confidence).toFixed(3)}</td><td>${e.reason}</td><td>${Number(e.equity).toFixed(2)}</td>`;
          rows.appendChild(tr);
        }
      }

      document.getElementById('refresh').addEventListener('click', refresh);
      refresh();
    </script>
  </body>
</html>
"""


def make_handler(config_path: str, data_path: str):
    class DashboardHandler(BaseHTTPRequestHandler):
        def _send_json(self, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _send_html(self, html: str) -> None:
            body = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path == "/":
                self._send_html(HTML)
                return

            if self.path == "/api/session":
                config = load_config(config_path)
                df = load_ohlcv_csv(data_path)
                result = run_paper_session(df, config)
                self._send_json(result.to_dict())
                return

            self.send_response(404)
            self.end_headers()

        def log_message(self, format: str, *args) -> None:
            return

    return DashboardHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Run web dashboard for crypto ML trading bot")
    parser.add_argument("--config", required=True, help="Path to YAML config")
    parser.add_argument("--data", required=True, help="Path to OHLCV CSV")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind")
    parser.add_argument("--port", default=8000, type=int, help="Port to bind")
    args = parser.parse_args()

    handler = make_handler(args.config, args.data)
    server = HTTPServer((args.host, args.port), handler)
    print(f"Dashboard running at http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
