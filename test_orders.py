from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_place_market_order():
    response = client.post("/api/v1/orders", json={
        "symbol": "TCS",
        "orderType": "BUY",
        "orderStyle": "MARKET",
        "quantity": 5
    })
    assert response.status_code == 200
    assert response.json()["status"] == "EXECUTED"
