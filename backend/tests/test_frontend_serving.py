from fastapi.testclient import TestClient

from app import main


def test_built_frontend_is_served_with_client_route_fallback(tmp_path, monkeypatch, db_session):
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<div id=root></div>")
    (tmp_path / "assets" / "app.js").write_text("console.log(1)")
    (tmp_path.parent / "secret.txt").write_text("nope")
    monkeypatch.setattr(main, "FRONTEND_DIST", tmp_path)
    client = TestClient(main.create_app(run_lifespan=False))

    assert client.get("/").text == "<div id=root></div>"
    assert client.get("/meetings/42").text == "<div id=root></div>"  # deep link -> React router
    assert client.get("/assets/app.js").text == "console.log(1)"
    assert "nope" not in client.get("/..%2Fsecret.txt").text
    assert client.get("/api/does-not-exist").status_code == 404
    assert client.get("/api/health").json() == {"ok": True}
