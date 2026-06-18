"""Motor armónico de Cadencia — teoría musical PURA (sin Ableton).

Convierte tono + modo + progresión por grados romanos en acordes con notas reales.
Habilita bajo (roots), acordes (voicings) y melodía (notas de acorde/escala) coherentes.
"""

NOTE_TO_SEMITONE = {
    "C": 0, "B#": 0,
    "C#": 1, "Db": 1,
    "D": 2,
    "D#": 3, "Eb": 3,
    "E": 4, "Fb": 4,
    "F": 5, "E#": 5,
    "F#": 6, "Gb": 6,
    "G": 7,
    "G#": 8, "Ab": 8,
    "A": 9,
    "A#": 10, "Bb": 10,
    "B": 11, "Cb": 11,
}

# Intervalos (en semitonos) de cada modo desde la tónica.
MODES = {
    "eolico":          [0, 2, 3, 5, 7, 8, 10],   # menor natural
    "menor_armonica":  [0, 2, 3, 5, 7, 8, 11],
    "frigio":          [0, 1, 3, 5, 7, 8, 10],
    "dorico":          [0, 2, 3, 5, 7, 9, 10],
    "jonico":          [0, 2, 4, 5, 7, 9, 11],   # mayor
}

# Grado romano -> índice de grado (0-based). La MAYÚSCULA = tríada mayor, minúscula = menor.
_ROMAN_INDEX = {"i": 0, "ii": 1, "iii": 2, "iv": 3, "v": 4, "vi": 5, "vii": 6}

# Intervalos de tríada por calidad (en semitonos desde el root).
_TRIAD = {"maj": [0, 4, 7], "min": [0, 3, 7]}


def note_to_semitone(name):
    """'C', 'D#', 'Eb' -> pitch class 0..11."""
    if name not in NOTE_TO_SEMITONE:
        raise ValueError("Nota desconocida: %r" % name)
    return NOTE_TO_SEMITONE[name]


def scale(tonic, mode):
    """Devuelve las pitch-classes (0..11) del modo desde la tónica."""
    if mode not in MODES:
        raise ValueError("Modo desconocido: %r (disponibles: %s)" % (mode, ", ".join(MODES)))
    root = note_to_semitone(tonic)
    return [(root + iv) % 12 for iv in MODES[mode]]


def _degree_index_and_quality(roman):
    key = roman.lower()
    if key not in _ROMAN_INDEX:
        raise ValueError("Grado romano inválido: %r" % roman)
    quality = "maj" if roman.isupper() else "min"
    return _ROMAN_INDEX[key], quality


def progression_to_chords(degrees, tonic, mode):
    """Lista de acordes {grado, root, chord_tones[]} en pitch-classes (0..11)."""
    sc = scale(tonic, mode)
    chords = []
    for roman in degrees:
        idx, quality = _degree_index_and_quality(roman)
        root = sc[idx]
        tones = [(root + iv) % 12 for iv in _TRIAD[quality]]
        chords.append({"grado": roman, "root": root, "chord_tones": tones})
    return chords


def pitch_to_midi(pitch_class, octave):
    """pitch_class 0..11 + octava (C4=60) -> nota MIDI. C4 = octava 4 = 60."""
    return 12 * (octave + 1) + pitch_class


def voicing(chord, octave=4, inversion=0):
    """Realiza el acorde como notas MIDI ascendentes en la octava dada.

    inversion=0: posición fundamental. inversion=k: sube las k notas más graves una octava.
    """
    pcs = list(chord["chord_tones"])
    # Construir ascendente desde el root para que no se crucen las voces.
    midi = []
    prev = pitch_to_midi(pcs[0], octave)
    midi.append(prev)
    for pc in pcs[1:]:
        n = pitch_to_midi(pc, octave)
        while n <= prev:
            n += 12
        midi.append(n)
        prev = n
    for k in range(inversion):
        midi[k % len(midi)] += 12
    return sorted(midi)
