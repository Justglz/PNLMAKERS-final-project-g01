from src.app.main import app, server


def test_home_page_responds():
    response = server.test_client().get("/")

    assert response.status_code == 200
    assert "MarketPulse" in response.text


def test_default_choices_are_in_the_options():
    parts = {part.id: part for part in app.layout()._traverse() if getattr(part, "id", None)}

    assert parts["period"].value == 12
    assert parts["period"].value in [option["value"] for option in parts["period"].options]
    assert parts["event"].value == "2026-11-19"
    assert parts["event"].value in [option["value"] for option in parts["event"].options]


def test_every_callback_id_is_in_the_layout():
    page_ids = {part.id for part in app.layout()._traverse() if getattr(part, "id", None)}
    dependencies = server.test_client().get("/_dash-dependencies").json

    used = {item["id"] for callback in dependencies for item in callback["inputs"]}
    for callback in dependencies:
        outputs = callback["output"].strip(".").split("...")
        used |= {output.rsplit(".", 1)[0] for output in outputs}

    assert len(dependencies) == 2
    assert used <= page_ids
