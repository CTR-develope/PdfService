from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "Universal Publishing PDF"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["ok"] is True
    assert data["engine"] == "weasyprint"


def test_render_pdf():
    response = client.post(
        "/render",
        json={
            "html": "<html><body><h1>Hello PDF</h1></body></html>",
            "page_size": "A5",
            "margin_mm": 20,
        },
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


def test_invalid_page_size():
    response = client.post(
        "/render",
        json={
            "html": "<html><body>Test</body></html>",
            "page_size": "INVALID",
        },
    )

    assert response.status_code == 422


def test_empty_html():
    response = client.post(
        "/render",
        json={"html": ""},
    )

    assert response.status_code == 422


def test_invalid_margin():
    response = client.post(
        "/render",
        json={
            "html": "<html><body>Test</body></html>",
            "margin_mm": 100,
        },
    )

    assert response.status_code == 422
