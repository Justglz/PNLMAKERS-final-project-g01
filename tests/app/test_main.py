from src.app.main import server


def test_home_page_responds():
    response = server.test_client().get("/")

    assert response.status_code == 200
    assert "MarketPulse" in response.text
