from cadencia.creative import section


def test_generate_section_verso_has_active_layers():
    result = section.generate_section("reggaeton_feid", "verso", key="D#m", seed=1, spice=0)
    assert result["section"] == "verso"
    assert result["bpm"] == 120
    # en verso: drums, bass, chords, melody activos (segun estructura de la card)
    assert set(["drums", "bass", "chords", "melody"]).issubset(result["layers"].keys())
    assert len(result["layers"]["drums"]) > 0
    # paleta y mezcla presentes para la orquestacion
    assert "bass" in result["paleta_sonido"]
    assert result["mezcla"]["sidechain"]["device"] == "Compressor"


def test_generate_section_intro_omits_drums():
    result = section.generate_section("reggaeton_feid", "intro", key="D#m", seed=1, spice=0)
    # en intro la card desactiva drums/bass/melody, deja chords
    assert "drums" not in result["layers"]
    assert "chords" in result["layers"]


def test_generate_section_reproducible():
    a = section.generate_section("reggaeton_feid", "verso", key="D#m", seed=9, spice=0)
    b = section.generate_section("reggaeton_feid", "verso", key="D#m", seed=9, spice=0)
    assert a == b
