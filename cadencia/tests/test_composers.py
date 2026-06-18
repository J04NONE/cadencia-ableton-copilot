import random
from cadencia.creative import composers, harmony, style_loader


def _profile():
    return style_loader.load("reggaeton_feid")


def test_note_shape():
    n = composers.note(36, 0.0, 0.25, 100)
    assert set(n.keys()) == {"pitch", "start_time", "duration", "velocity", "mute"}
    assert n["pitch"] == 36 and n["velocity"] == 100


def test_compose_drums_returns_notes_with_kick_and_clap():
    notes = composers.compose_drums(_profile(), rng=random.Random(1), spice=0, length=4.0)
    pitches = {n["pitch"] for n in notes}
    assert composers.KICK in pitches
    assert composers.CLAP in pitches
    # todas las notas dentro del compás
    assert all(0.0 <= n["start_time"] < 4.0 for n in notes)


def test_compose_drums_reproducible():
    a = composers.compose_drums(_profile(), rng=random.Random(7), spice=0, length=4.0)
    b = composers.compose_drums(_profile(), rng=random.Random(7), spice=0, length=4.0)
    assert a == b


def test_compose_bass_follows_chord_roots():
    profile = _profile()
    chords = harmony.progression_to_chords(["i", "VI", "III", "VII"], "D#", "eolico")
    notes = composers.compose_bass(profile, chords, rng=random.Random(1), spice=0, length=16.0)
    assert len(notes) > 0
    # La primera nota del bajo debe estar en la pitch-class del root del primer acorde (i = D#, pc 3)
    assert notes[0]["pitch"] % 12 == chords[0]["root"]
    # Bajo en registro grave (debajo de C3=48)
    assert all(n["pitch"] < 48 for n in notes)


def test_compose_chords_voices_progression():
    profile = _profile()
    chords = harmony.progression_to_chords(["i", "VI", "III", "VII"], "D#", "eolico")
    notes = composers.compose_chords(profile, chords, rng=random.Random(1), spice=0, length=16.0)
    assert len(notes) > 0
    # Las notas del primer acorde deben pertenecer a sus chord_tones (pitch-class)
    first_chord_pcs = set(chords[0]["chord_tones"])
    early = [n for n in notes if n["start_time"] < 4.0]
    assert all(n["pitch"] % 12 in first_chord_pcs for n in early)


def test_compose_melody_uses_signature_and_scale():
    profile = _profile()
    chords = harmony.progression_to_chords(["i", "VI", "III", "VII"], "D#", "eolico")
    scale_pcs = set(harmony.scale("D#", "eolico"))
    notes = composers.compose_melody(profile, chords, rng=random.Random(3), spice=0,
                                     length=16.0, tonic="D#", mode="eolico")
    assert len(notes) >= 4  # al menos un enunciado del lick (contorno de 4 notas)
    # toda nota de melodía pertenece a la escala (anclaje al tono)
    assert all(n["pitch"] % 12 in scale_pcs for n in notes)
    # registro agudo (campana): por encima de C5=72
    assert all(n["pitch"] >= 72 for n in notes)


def test_compose_melody_reproducible():
    profile = _profile()
    chords = harmony.progression_to_chords(["i", "VI", "III", "VII"], "D#", "eolico")
    a = composers.compose_melody(profile, chords, rng=random.Random(5), spice=0,
                                 length=16.0, tonic="D#", mode="eolico")
    b = composers.compose_melody(profile, chords, rng=random.Random(5), spice=0,
                                 length=16.0, tonic="D#", mode="eolico")
    assert a == b


def test_humanize_swing_shifts_offbeat_not_downbeat():
    # perfil controlado: SOLO swing, sin jitter ni velocity_random, para aislar el swing.
    profile = {"humanizacion": {"swing": 0.15, "jitter": 0.0, "velocity_random": 0.0}}
    notes = [composers.note(42, 0.0, 0.2, 80), composers.note(42, 0.5, 0.2, 80)]
    out = composers.humanize(notes, profile, rng=random.Random(0))
    assert out[0]["start_time"] == 0.0          # downbeat intacto
    assert out[1]["start_time"] > 0.5           # offbeat retrasado por el swing


def test_humanize_reproducible_with_real_card():
    profile = _profile()  # card real (incluye jitter -> mueve todas las notas)
    def base():
        return [composers.note(42, 0.0, 0.2, 80), composers.note(42, 0.5, 0.2, 80)]
    a = composers.humanize(base(), profile, rng=random.Random(2))
    b = composers.humanize(base(), profile, rng=random.Random(2))
    assert a == b                               # misma seed -> mismo resultado
