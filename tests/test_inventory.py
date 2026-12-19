"""API tests for the inventory business rules."""


def test_create_and_list_products(client, product):
    assert product["name"] == "Wireless Mouse"
    assert [p["id"] for p in client.get("/products").json()] == [product["id"]]


def test_rejects_invalid_product(client):
    assert client.post("/products", json={"name": "X", "price": 0, "quantity": -1}).status_code == 422


def test_update_changes_name_and_price_but_not_quantity(client, product):
    r = client.put(f"/products/{product['id']}", json={"name": "Gaming Mouse", "price": 20})
    assert r.status_code == 200
    assert r.json()["name"] == "Gaming Mouse"
    assert r.json()["quantity"] == 10


def test_update_missing_product_returns_404(client):
    assert client.put("/products/999", json={"name": "Nope", "price": 1}).status_code == 404


def test_stock_in_and_out_record_movements(client, product):
    pid = product["id"]
    assert client.post(f"/products/{pid}/stock-in?amount=5").json()["quantity"] == 15
    assert client.post(f"/products/{pid}/stock-out?amount=12").json()["quantity"] == 3
    moves = client.get(f"/stock-movements?product_id={pid}").json()
    assert sorted((m["movement_type"], m["amount"]) for m in moves) == [("stock_in", 5), ("stock_out", 12)]


def test_stock_cannot_go_below_zero(client, product):
    pid = product["id"]
    r = client.post(f"/products/{pid}/stock-out?amount=11")
    assert r.status_code == 400
    # A failed operation changes nothing and records nothing.
    assert client.get("/products").json()[0]["quantity"] == 10
    assert client.get(f"/stock-movements?product_id={pid}").json() == []


def test_stock_operations_on_missing_product_return_404(client):
    assert client.post("/products/999/stock-in?amount=1").status_code == 404
    assert client.post("/products/999/stock-out?amount=1").status_code == 404


def test_amount_must_be_positive(client, product):
    assert client.post(f"/products/{product['id']}/stock-in?amount=0").status_code == 422


def test_cannot_delete_product_with_history(client, product):
    pid = product["id"]
    client.post(f"/products/{pid}/stock-in?amount=1")
    assert client.delete(f"/products/{pid}").status_code == 409


def test_delete_product_without_history(client, product):
    assert client.delete(f"/products/{product['id']}").status_code == 200
    assert client.get("/products").json() == []


def test_search_is_case_insensitive(client, product):
    assert len(client.get("/products/search?name=MOUSE").json()) == 1
    assert client.get("/products/search?name=keyboard").json() == []


def test_low_stock(client, product):
    client.post("/products", json={"name": "Webcam", "price": 35, "quantity": 2})
    names = [p["name"] for p in client.get("/products/low-stock?limit=5").json()]
    assert names == ["Webcam"]
