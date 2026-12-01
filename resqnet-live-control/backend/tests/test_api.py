"""FastAPI endpoint tests in Offline/Demo mode."""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["mode"] == "offline"
    assert data["pt_connected"] is False


def test_topology_endpoint():
    resp = client.get("/api/topology")
    assert resp.status_code == 200
    data = resp.json()
    device_names = {d["name"] for d in data["devices"]}
    assert {"R-CORE", "R-CTRL", "R-H1", "R-H2", "R-H3", "R-AMB"}.issubset(device_names)
    assert len(data["links"]) >= 7


def test_diagnostics_ping_dns_http():
    ping = client.post(
        "/api/diagnostics/ping",
        json={"source": "R-H1", "destination": "10.10.0.66", "count": 4},
    )
    assert ping.status_code == 200
    assert ping.json()["success"] is True

    dns = client.post("/api/diagnostics/dns", json={"hostname": "www.resqnet.local"})
    assert dns.status_code == 200
    assert "10.10.0.66" in dns.json()["output"]

    http = client.post("/api/diagnostics/http", json={"url": "http://www.resqnet.local"})
    assert http.status_code == 200
    assert http.json()["success"] is True


def test_cli_safety_blocking():
    blocked = client.post(
        "/api/cli/execute",
        json={"device": "R-CORE", "command": "reload"},
    )
    assert blocked.status_code == 403

    disruptive_unconfirmed = client.post(
        "/api/cli/execute",
        json={"device": "R-CORE", "command": "shutdown", "confirmed": False},
    )
    assert disruptive_unconfirmed.status_code == 409

    ok = client.post(
        "/api/cli/execute",
        json={"device": "R-CORE", "command": "show ip route"},
    )
    assert ok.status_code == 200
    assert "[OFFLINE MODE]" in ok.json()["output"]


def test_experiments_list_and_confirmation():
    resp = client.get("/api/experiments")
    assert resp.status_code == 200
    assert "E1_BASELINE" in resp.json()
    assert "E2_H1_LINK_FAIL" in resp.json()

    unconfirmed = client.post(
        "/api/experiments/E2_H1_LINK_FAIL/start",
        json={"confirmation": False},
    )
    assert unconfirmed.status_code == 400

