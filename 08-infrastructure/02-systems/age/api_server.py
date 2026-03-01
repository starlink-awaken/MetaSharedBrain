"""AGE REST API Server — FastAPI-based HTTP interface for AGE management.

Exposes:
  GET  /          → inline HTML dashboard (auto-refreshes every 60 s)
  GET  /health    → {"status":"ok","version":"1.0","engine":"running|stopped"}
  GET  /status    → AGEEngine.get_status() dict
  GET  /policies  → list of policies from age-policies.yaml
  POST /policies/{name}/trigger → trigger a named policy manually
  GET  /metrics   → Prometheus text exposition format
  GET  /alerts    → recent alerts (or empty list if unavailable)

The server degrades gracefully when the AGE engine has not been started.
"""
from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

# ── Path bootstrap so `age.*` imports resolve correctly ───────────────────
_HERE = Path(__file__).resolve()
_ROOT = _HERE.parent.parent.parent.parent.parent  # SharedBrain root
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

try:
    import lib.bootstrap  # noqa: F401 — sets up all source-root paths
except ImportError:
    pass  # Running from a context that already has paths configured

from fastapi import Depends, FastAPI, HTTPException  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import HTMLResponse, PlainTextResponse  # noqa: E402

from age.metrics_exporter import PrometheusFormatter, get_uptime  # noqa: E402

logger = logging.getLogger(__name__)

# ── Version ────────────────────────────────────────────────────────────────
_VERSION = "1.0"

# ── Engine singleton ───────────────────────────────────────────────────────
_engine_instance: Any | None = None


def set_engine(engine: Any) -> None:
    """Register an already-initialised AGEEngine with the API server."""
    global _engine_instance  # noqa: PLW0603
    _engine_instance = engine


def get_engine() -> Any | None:
    """FastAPI dependency: returns the engine singleton (or None if not set)."""
    return _engine_instance


# ── Policies YAML loader ────────────────────────────────────────────────────

def _load_policies_yaml() -> list[dict]:
    """Load policies from age-policies.yaml and return raw list."""
    yaml_path = _ROOT / "04-governance" / "04-policies" / "age-policies.yaml"
    try:
        import yaml  # type: ignore[import-untyped]

        with yaml_path.open() as fh:
            data = yaml.safe_load(fh) or {}
        return data.get("policies", [])
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not load policies YAML: %s", exc)
        return []


# ── FastAPI app ─────────────────────────────────────────────────────────────

@asynccontextmanager
async def _lifespan(application: FastAPI):  # noqa: ARG001
    logger.info("AGE API server starting up (version %s)", _VERSION)
    yield
    logger.info("AGE API server shutting down")


app = FastAPI(
    title="AGE Management API",
    description="REST interface for the Autonomous Governance Engine",
    version=_VERSION,
    lifespan=_lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Helpers ─────────────────────────────────────────────────────────────────

def _engine_state(engine: Any | None) -> str:
    if engine is None:
        return "stopped"
    try:
        return "running" if engine.get_status().get("running", False) else "stopped"
    except Exception:  # noqa: BLE001
        return "degraded"


def _safe_status(engine: Any | None) -> dict:
    if engine is None:
        return {"running": False, "degraded": True, "reason": "engine not initialised"}
    try:
        return engine.get_status()
    except Exception as exc:  # noqa: BLE001
        return {"running": False, "degraded": True, "reason": str(exc)}


# ── Endpoints ──────────────────────────────────────────────────────────────

@app.get("/health")
def health(engine: Any = Depends(get_engine)) -> dict:
    """Liveness + readiness check."""
    return {"status": "ok", "version": _VERSION, "engine": _engine_state(engine)}


@app.get("/status")
def status(engine: Any = Depends(get_engine)) -> dict:
    """Full AGE engine status."""
    return _safe_status(engine)


@app.get("/policies")
def list_policies() -> list[dict]:
    """Return all policies defined in age-policies.yaml."""
    return _load_policies_yaml()


@app.post("/policies/{name}/trigger")
def trigger_policy(name: str, engine: Any = Depends(get_engine)) -> dict:
    """Manually trigger a named policy.  Returns execution_id on success."""
    if engine is None:
        raise HTTPException(status_code=503, detail="AGE engine not initialised")
    execution_id = engine.trigger_manual(name)
    if execution_id is None:
        raise HTTPException(
            status_code=404,
            detail=f"Policy '{name}' not found or was rejected by the governor",
        )
    return {"execution_id": execution_id, "policy": name, "status": "scheduled"}


@app.get("/metrics", response_class=PlainTextResponse)
def metrics(engine: Any = Depends(get_engine)) -> str:
    """Prometheus text exposition format metrics."""
    status_dict = _safe_status(engine)
    formatter = PrometheusFormatter()
    return formatter.format_from_engine_status(status_dict, get_uptime())


@app.get("/alerts")
def alerts(engine: Any = Depends(get_engine)) -> dict:  # noqa: ARG001
    """Return recent alerts.  Falls back to empty list when unavailable."""
    try:
        # Attempt to read from notification capability if attached to engine
        if engine is not None and hasattr(engine, "capability_manager"):
            cap = engine.capability_manager.get_capability("notification")
            if cap and hasattr(cap, "get_recent_alerts"):
                return {"alerts": cap.get_recent_alerts()}
    except Exception:  # noqa: BLE001
        pass
    return {"alerts": []}


# ── Inline HTML dashboard ──────────────────────────────────────────────────

_DASHBOARD_HTML = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AGE Dashboard</title>
  <style>
    :root {
      --bg: #0f1117;
      --surface: #1a1d27;
      --border: #2a2d3e;
      --accent: #6c63ff;
      --green: #22c55e;
      --yellow: #f59e0b;
      --red: #ef4444;
      --text: #e2e8f0;
      --muted: #64748b;
      --radius: 8px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: 'Inter', system-ui, sans-serif; min-height: 100vh; }
    header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1rem 2rem; display: flex; align-items: center; gap: 1rem; }
    header h1 { font-size: 1.25rem; font-weight: 700; letter-spacing: -0.02em; }
    header h1 span { color: var(--accent); }
    .badge { padding: 0.25rem 0.75rem; border-radius: 999px; font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; }
    .badge-green  { background: #14532d; color: var(--green); }
    .badge-yellow { background: #78350f; color: var(--yellow); }
    .badge-red    { background: #7f1d1d; color: var(--red); }
    .refresh-info { margin-left: auto; font-size: 0.75rem; color: var(--muted); }
    main { padding: 2rem; max-width: 1400px; margin: 0 auto; }
    section { margin-bottom: 2rem; }
    h2 { font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--muted); margin-bottom: 1rem; }
    .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 1rem; }
    .card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.25rem; }
    .card .label { font-size: 0.7rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; }
    .card .value { font-size: 2rem; font-weight: 700; margin-top: 0.25rem; }
    .card .sub { font-size: 0.75rem; color: var(--muted); margin-top: 0.25rem; }
    table { width: 100%; border-collapse: collapse; background: var(--surface); border-radius: var(--radius); overflow: hidden; }
    thead { background: #12151f; }
    th { text-align: left; padding: 0.75rem 1rem; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); }
    td { padding: 0.75rem 1rem; font-size: 0.85rem; border-top: 1px solid var(--border); }
    tr:hover td { background: rgba(108,99,255,0.05); }
    button.trigger { background: var(--accent); color: #fff; border: none; padding: 0.35rem 0.8rem; border-radius: var(--radius); font-size: 0.75rem; cursor: pointer; transition: opacity 0.2s; }
    button.trigger:hover { opacity: 0.8; }
    button.trigger:disabled { opacity: 0.4; cursor: not-allowed; }
    .pill { display: inline-block; padding: 0.15rem 0.5rem; border-radius: 999px; font-size: 0.7rem; font-weight: 600; }
    .pill-L0 { background:#312e81; color:#a5b4fc; }
    .pill-L2 { background:#164e63; color:#67e8f9; }
    .pill-L4 { background:#14532d; color:#86efac; }
    .toast { position: fixed; bottom: 1.5rem; right: 1.5rem; background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 0.75rem 1.25rem; font-size: 0.85rem; transform: translateY(4rem); opacity:0; transition: all 0.3s; pointer-events:none; max-width: 320px; }
    .toast.show { transform: translateY(0); opacity: 1; }
    #countdown { font-variant-numeric: tabular-nums; }
  </style>
</head>
<body>
<header>
  <h1>🤖 <span>AGE</span> Dashboard</h1>
  <span id="engine-badge" class="badge badge-yellow">loading…</span>
  <span class="refresh-info">auto-refresh in <span id="countdown">60</span>s</span>
</header>
<main>
  <section>
    <h2>Overview</h2>
    <div class="cards" id="metric-cards">
      <div class="card"><div class="label">Policies Loaded</div><div class="value" id="m-policies">—</div></div>
      <div class="card"><div class="label">Capabilities</div><div class="value" id="m-caps">—</div></div>
      <div class="card"><div class="label">Queue Size</div><div class="value" id="m-queue">—</div></div>
      <div class="card"><div class="label">Uptime</div><div class="value" id="m-uptime">—</div><div class="sub">seconds</div></div>
    </div>
  </section>
  <section>
    <h2>Policies</h2>
    <table>
      <thead><tr><th>Name</th><th>Layer</th><th>Capability</th><th>Triggers</th><th>Action</th></tr></thead>
      <tbody id="policy-table"></tbody>
    </table>
  </section>
</main>
<div class="toast" id="toast"></div>

<script>
  let countdown = 60;
  const BASE = window.location.origin;

  function fmt(sec) {
    if (sec < 120) return sec.toFixed(0) + 's';
    if (sec < 7200) return (sec/60).toFixed(1) + 'm';
    return (sec/3600).toFixed(1) + 'h';
  }

  function showToast(msg, ok=true) {
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.style.borderColor = ok ? 'var(--green)' : 'var(--red)';
    t.classList.add('show');
    setTimeout(() => t.classList.remove('show'), 3000);
  }

  async function loadStatus() {
    try {
      const r = await fetch(BASE + '/health');
      const d = await r.json();
      const badge = document.getElementById('engine-badge');
      if (d.engine === 'running') {
        badge.textContent = '● Running';
        badge.className = 'badge badge-green';
      } else if (d.engine === 'stopped') {
        badge.textContent = '○ Stopped';
        badge.className = 'badge badge-red';
      } else {
        badge.textContent = '⚠ Degraded';
        badge.className = 'badge badge-yellow';
      }
    } catch(e) {
      const badge = document.getElementById('engine-badge');
      badge.textContent = '✕ Unreachable';
      badge.className = 'badge badge-red';
    }
  }

  async function loadMetrics() {
    try {
      const r = await fetch(BASE + '/status');
      const d = await r.json();
      document.getElementById('m-policies').textContent = d.policies_loaded ?? '—';
      document.getElementById('m-caps').textContent = d.capabilities_registered ?? '—';
      document.getElementById('m-queue').textContent = d.scheduler?.queue_size ?? '—';
    } catch(_) {}

    try {
      const r = await fetch(BASE + '/metrics');
      const text = await r.text();
      const upMatch = text.match(/^age_engine_uptime_seconds (\\S+)/m);
      if (upMatch) document.getElementById('m-uptime').textContent = fmt(parseFloat(upMatch[1]));
    } catch(_) {}
  }

  async function loadPolicies() {
    try {
      const r = await fetch(BASE + '/policies');
      const policies = await r.json();
      const tbody = document.getElementById('policy-table');
      tbody.innerHTML = '';
      if (!policies.length) {
        tbody.innerHTML = '<tr><td colspan="5" style="color:var(--muted);text-align:center">No policies found</td></tr>';
        return;
      }
      for (const p of policies) {
        const layer = p.layer || '—';
        const triggers = (p.triggers || []).map(t => t.type).join(', ') || '—';
        const pill = `<span class="pill pill-${layer}">${layer}</span>`;
        const btn = `<button class="trigger" onclick="triggerPolicy('${p.name}', this)">▶ Trigger</button>`;
        const tr = document.createElement('tr');
        tr.innerHTML = `<td>${p.name}</td><td>${pill}</td><td>${p.capability || '—'}</td><td>${triggers}</td><td>${btn}</td>`;
        tbody.appendChild(tr);
      }
    } catch(e) {
      document.getElementById('policy-table').innerHTML = '<tr><td colspan="5" style="color:var(--red)">Failed to load policies</td></tr>';
    }
  }

  async function triggerPolicy(name, btn) {
    btn.disabled = true;
    btn.textContent = '…';
    try {
      const r = await fetch(BASE + '/policies/' + encodeURIComponent(name) + '/trigger', { method: 'POST' });
      const d = await r.json();
      if (r.ok) {
        showToast('✓ Scheduled: ' + (d.execution_id || name));
      } else {
        showToast('✕ ' + (d.detail || 'trigger failed'), false);
      }
    } catch(e) {
      showToast('✕ Network error', false);
    } finally {
      btn.disabled = false;
      btn.textContent = '▶ Trigger';
    }
  }

  function refresh() {
    loadStatus();
    loadMetrics();
    loadPolicies();
    countdown = 60;
  }

  refresh();

  setInterval(() => {
    countdown--;
    document.getElementById('countdown').textContent = countdown;
    if (countdown <= 0) refresh();
  }, 1000);
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def dashboard() -> HTMLResponse:
    """Inline HTML management dashboard."""
    return HTMLResponse(content=_DASHBOARD_HTML, status_code=200)


# ── Server entrypoint ──────────────────────────────────────────────────────

def start_server(host: str = "0.0.0.0", port: int = 8080) -> None:  # noqa: S104
    """Start the AGE API server with uvicorn (if available) or a stdlib fallback."""
    try:
        import uvicorn  # type: ignore[import-untyped]

        logger.info("Starting AGE API server on %s:%d (uvicorn)", host, port)
        uvicorn.run(app, host=host, port=port)
    except ImportError:
        _start_stdlib_server(host, port)


def _start_stdlib_server(host: str, port: int) -> None:
    """Minimal stdlib WSGI-ish fallback server (wraps ASGI app via anyio)."""
    import json
    from http.server import BaseHTTPRequestHandler, HTTPServer

    logger.info("Starting AGE API server on %s:%d (stdlib fallback)", host, port)

    # Build a very lightweight synchronous HTTP bridge
    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):  # noqa: ANN001, ANN002
            logger.debug(fmt, *args)

        def _send(self, code: int, body: str, content_type: str = "application/json") -> None:
            encoded = body.encode()
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def do_GET(self) -> None:  # noqa: N802
            engine = get_engine()
            if self.path in ("/", ""):
                self._send(200, _DASHBOARD_HTML, "text/html; charset=utf-8")
            elif self.path == "/health":
                self._send(200, json.dumps({"status": "ok", "version": _VERSION, "engine": _engine_state(engine)}))
            elif self.path == "/status":
                self._send(200, json.dumps(_safe_status(engine)))
            elif self.path == "/policies":
                self._send(200, json.dumps(_load_policies_yaml()))
            elif self.path == "/metrics":
                formatter = PrometheusFormatter()
                text = formatter.format_from_engine_status(_safe_status(engine), get_uptime())
                self._send(200, text, "text/plain; version=0.0.4; charset=utf-8")
            elif self.path == "/alerts":
                self._send(200, json.dumps({"alerts": []}))
            else:
                self._send(404, json.dumps({"detail": "Not found"}))

        def do_POST(self) -> None:  # noqa: N802
            if self.path.startswith("/policies/") and self.path.endswith("/trigger"):
                parts = self.path.rstrip("/").split("/")
                # /policies/{name}/trigger → parts[-2] is the name
                policy_name = parts[-2]
                engine = get_engine()
                if engine is None:
                    self._send(503, json.dumps({"detail": "AGE engine not initialised"}))
                    return
                exec_id = engine.trigger_manual(policy_name)
                if exec_id is None:
                    self._send(404, json.dumps({"detail": f"Policy '{policy_name}' not found or rejected"}))
                else:
                    self._send(200, json.dumps({"execution_id": exec_id, "policy": policy_name, "status": "scheduled"}))
            else:
                self._send(404, json.dumps({"detail": "Not found"}))

    server = HTTPServer((host, port), _Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
