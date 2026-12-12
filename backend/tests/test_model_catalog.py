from app.model_catalog import MODELS, list_models


def test_catalog_has_small_models_for_core_tasks():
    tasks = {item["task"] for item in list_models()}
    assert any("chat" in task for task in tasks)
    assert "coding" in tasks
    assert "vision / image chat" in tasks
    assert "speech recognition / STT" in tasks
    assert any("embeddings" in task for task in tasks)


def test_gated_and_custom_license_models_are_not_download_enabled():
    assert MODELS["functiongemma-270m"]["gated"] is True
    assert MODELS["functiongemma-270m"]["download_allowed"] is False
    assert MODELS["lfm25-230m"]["download_allowed"] is False
    assert MODELS["mobilemoe-s-13b"]["download_allowed"] is False
    assert MODELS["mobilemoe-s-13b"]["architecture"] == "mobilemoe"
    assert MODELS["mobilemoe-s-13b"]["parameters"] == "1.3B total / 272M active"


def test_catalog_marks_all_models_not_supported_by_nsee_until_adapter_exists():
    assert all(item["execution"] == "not-supported-yet" for item in list_models())
