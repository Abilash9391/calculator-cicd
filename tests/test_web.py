import pytest
from fastapi.testclient import TestClient

from calculator import web
from calculator.cli import main


@pytest.fixture
def client(tmp_path):
    return TestClient(web.create_app(static_dir=tmp_path / "missing"))


def test_operations(client):
    resp = client.get("/api/operations")
    assert resp.status_code == 200
    assert resp.json() == ["add", "divide", "multiply", "power", "subtract"]


@pytest.mark.parametrize(
    "operation,a,b,expected",
    [
        ("add", 2, 3, 5),
        ("subtract", 10, 4, 6),
        ("multiply", 6, 7, 42),
        ("divide", 10, 4, 2.5),
        ("power", 2, 10, 1024),
        ("add", 1.5, 2.25, 3.75),
    ],
)
def test_calculate(client, operation, a, b, expected):
    resp = client.post("/api/calculate", json={"operation": operation, "a": a, "b": b})
    assert resp.status_code == 200
    assert resp.json() == {"result": expected}


def test_int_result_stays_int(client):
    resp = client.post("/api/calculate", json={"operation": "add", "a": 2, "b": 3})
    assert resp.text == '{"result":5}'


def test_divide_by_zero(client):
    resp = client.post("/api/calculate", json={"operation": "divide", "a": 1, "b": 0})
    assert resp.status_code == 400
    assert resp.json() == {"detail": "Cannot divide by zero"}


def test_unknown_operation(client):
    resp = client.post("/api/calculate", json={"operation": "modulo", "a": 1, "b": 2})
    assert resp.status_code == 422


def test_bad_number(client):
    resp = client.post("/api/calculate", json={"operation": "add", "a": "x", "b": 2})
    assert resp.status_code == 422


def test_serves_frontend(tmp_path):
    (tmp_path / "index.html").write_text("<h1>calc</h1>")
    resp = TestClient(web.create_app(static_dir=tmp_path)).get("/")
    assert resp.status_code == 200
    assert "<h1>calc</h1>" in resp.text


def test_serve_runs_uvicorn(monkeypatch):
    calls = {}

    def fake_run(app, host, port):
        calls.update(host=host, port=port)

    monkeypatch.setattr("uvicorn.run", fake_run)
    monkeypatch.setenv("PORT", "9000")
    assert main(["serve"]) == 0
    assert calls == {"host": "0.0.0.0", "port": 9000}
