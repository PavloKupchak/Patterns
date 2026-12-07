import math


def test_valid_request_returns_positive_number(client, valid):                 # 1
    r = client.post("/predict", json=valid)
    assert r.status_code == 200
    body = r.json()
    assert body["prediction"] > 0 and math.isfinite(body["prediction"])
    assert body["currency"] == "USD" and body["model_version"] == "v1"


def test_missing_field_returns_422(client, valid):                              # 2
    del valid["GrLivArea"]
    assert client.post("/predict", json=valid).status_code == 422


def test_negative_area_returns_422(client, valid):                              # 3
    valid["GrLivArea"] = -100
    assert client.post("/predict", json=valid).status_code == 422


def test_same_request_same_prediction(client, valid):                           # 4
    a = client.post("/predict", json=valid).json()["prediction"]
    b = client.post("/predict", json=valid).json()["prediction"]
    assert a == b


def test_unknown_neighborhood_is_not_server_error(client, valid):              # 5 (додатково)
    valid["Neighborhood"] = "Atlantis"
    r = client.post("/predict", json=valid)
    assert r.status_code == 200 and r.json()["prediction"] > 0


def test_invalid_category_returns_422(client, valid):
    valid["KitchenQual"] = "XX"
    assert client.post("/predict", json=valid).status_code == 422


def test_no_model_returns_503(client_no_model, valid):
    assert client_no_model.post("/predict", json=valid).status_code == 503
    assert client_no_model.get("/model/info").status_code == 503


def test_health_with_model(client):
    assert client.get("/health").json() == {"status": "ok", "model_loaded": True}


def test_health_without_model(client_no_model):
    assert client_no_model.get("/health").json() == {"status": "ok", "model_loaded": False}


def test_features_and_info(client):
    assert "feature_order" in client.get("/features").json()
    assert client.get("/model/info").json()["version"] == "v1"


def test_batch(client, valid):
    r = client.post("/predict/batch", json={"items": [valid, valid]})
    assert r.status_code == 200 and len(r.json()["predictions"]) == 2
    assert client.post("/predict/batch", json={"items": [valid] * 101}).status_code == 422
    assert client.post("/predict/batch", json={"items": []}).status_code == 422
