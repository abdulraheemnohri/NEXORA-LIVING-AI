from fastapi.testclient import TestClient
from app.main import app


def test_hugging_face_model_catalog_is_curated_and_nsee_not_ready():
    with TestClient(app) as client:
        response = client.get("/api/models")
        assert response.status_code == 200
        payload = response.json()
        assert payload["runtime"] == "NSEE native C runtime"
        assert payload["inference_status"] == "not-integrated"
        models = {item["id"]: item for item in payload["catalog"]}
        assert "qwen25-05b" in models
        assert "whisper-tiny" in models
        assert "minilm-l6" in models
        assert "mobilemoe-s-13b" in models
        assert models["mobilemoe-s-13b"]["download_allowed"] is False
        assert models["mobilemoe-s-13b"]["execution"] == "not-supported-yet"
        assert models["qwen25-05b"]["execution"] == "not-supported-yet"
        assert models["functiongemma-270m"]["gated"] is True


def test_gated_or_license_review_models_cannot_be_downloaded():
    with TestClient(app) as client:
        gated = client.post("/api/models/functiongemma-270m/download")
        license_review = client.post("/api/models/lfm25-230m/download")
        mobilemoe = client.post("/api/models/mobilemoe-s-13b/download")
        unknown = client.post("/api/models/not-in-catalog/download")
        assert gated.status_code == 403
        assert license_review.status_code == 403
        assert mobilemoe.status_code == 403
        assert unknown.status_code == 404


def test_model_inference_is_fail_closed():
    with TestClient(app) as client:
        response = client.post("/api/models/test")
        assert response.status_code == 409
