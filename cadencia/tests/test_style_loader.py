import pytest
from cadencia.creative import style_loader


def test_load_reggaeton_feid_profile():
    profile = style_loader.load("reggaeton_feid")
    assert profile["id"] == "reggaeton_feid"
    assert profile["bpm"]["default"] == 120
    assert profile["tono"]["default"] == "D#m"
    assert profile["progresiones"][0]["grados"] == ["i", "VI", "III", "VII"]
    assert "bass" in profile["paleta_sonido"]
    assert profile["estructura"]["verso"]["compases"] == 16


def test_list_style_cards_includes_reggaeton():
    ids = style_loader.list_cards()
    assert "reggaeton_feid" in ids


def test_load_unknown_card_raises():
    with pytest.raises(FileNotFoundError):
        style_loader.load("genero_inexistente")


def test_validate_rejects_missing_required_field():
    bad = {"nombre": "x"}  # falta 'id', 'tono', 'progresiones'...
    errors = style_loader.validate(bad)
    assert any("id" in e for e in errors)
