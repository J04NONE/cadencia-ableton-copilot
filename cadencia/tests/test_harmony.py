from cadencia.creative import harmony


def test_note_to_semitone():
    assert harmony.note_to_semitone("C") == 0
    assert harmony.note_to_semitone("D#") == 3
    assert harmony.note_to_semitone("Eb") == 3
    assert harmony.note_to_semitone("B") == 11


def test_scale_aeolian_dsharp_minor():
    # D#m eólico: D# E# F# G# A# B C#  → semitonos desde D#(3): 0,2,3,5,7,8,10
    scale = harmony.scale("D#", "eolico")
    assert scale == [3, 5, 6, 8, 10, 11, 1]


def test_progression_to_chords_dsharp_minor():
    # D#m eólico, progresión i VI III VII
    chords = harmony.progression_to_chords(["i", "VI", "III", "VII"], "D#", "eolico")
    assert [c["grado"] for c in chords] == ["i", "VI", "III", "VII"]
    # i = D# menor: root 3, tercera menor +3 -> 6, quinta +7 -> 10
    assert chords[0]["root"] == 3
    assert chords[0]["chord_tones"] == [3, 6, 10]
    # VI = B mayor: en eólico el 6º grado es B(11); mayúscula -> mayor (+4,+7)
    assert chords[1]["root"] == 11
    assert chords[1]["chord_tones"] == [11, 3, 6]


def test_progression_rejects_bad_degree():
    import pytest
    with pytest.raises(ValueError):
        harmony.progression_to_chords(["i", "Z"], "D#", "eolico")


def test_voicing_places_chord_in_octave():
    chord = {"grado": "i", "root": 3, "chord_tones": [3, 6, 10]}
    # octava 4 -> base MIDI 12*5 + pc. pitch_class 3 en octava 4 = 60+3=63 (C4=60).
    pitches = harmony.voicing(chord, octave=4)
    assert pitches[0] == 63          # root
    assert all(63 <= p < 63 + 12 for p in pitches)  # dentro de una octava ascendente
    assert pitches == sorted(pitches)


def test_voicing_inversion_raises_root():
    chord = {"grado": "i", "root": 3, "chord_tones": [3, 6, 10]}
    base = harmony.voicing(chord, octave=4, inversion=0)
    inv = harmony.voicing(chord, octave=4, inversion=1)
    # la primera inversión sube el root una octava
    assert inv[-1] == base[0] + 12
