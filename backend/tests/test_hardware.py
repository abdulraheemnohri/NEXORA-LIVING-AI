from app.hardware import hardware_inventory


def test_hardware_inventory_is_conservative():
    info = hardware_inventory()
    assert info["execution"]["runtime"] == "NSEE"
    assert info["execution"]["llama_cpp"] == "excluded"
    assert info["execution"]["qualcomm_qnn"] == "excluded"
    assert info["cpu"]["logical_cores"] >= 1
    for accelerator in info["accelerators"]:
        assert accelerator["verified"] is False
        assert accelerator["programmable"] is False
