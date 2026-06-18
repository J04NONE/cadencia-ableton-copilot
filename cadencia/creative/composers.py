"""Composers por capa de Cadencia (PUROS, sin Ableton).

Cada compose_* recibe (profile, [harmony_chords], rng, spice, length) y devuelve notas
{pitch, start_time, duration, velocity, mute} en beats. Dirigidos por la Style Card.
"""

from cadencia.creative import harmony as _harmony

# General MIDI drum map (coincide con genre_patterns.py / el Remote Script).
KICK = 36
SNARE = 38
CLAP = 39
CLOSED_HH = 42
OPEN_HH = 46

BEATS_PER_BAR = 4


def note(pitch, start, duration, velocity, mute=False):
    return {
        "pitch": int(pitch),
        "start_time": round(float(start), 4),
        "duration": round(float(duration), 4),
        "velocity": int(max(1, min(127, round(velocity)))),
        "mute": bool(mute),
    }


def _n_bars(length):
    return max(1, int(round(float(length) / BEATS_PER_BAR)))


def compose_drums(profile, rng, spice, length=4.0):
    """Dembow/perreo con tinte tech-house: kick en cada negra + clap en el tresillo dembow."""
    notes = []
    for bar in range(_n_bars(length)):
        b0 = bar * BEATS_PER_BAR
        # Kick: cuatro al piso (tinte tech-house del perreo Feid)
        for beat in range(BEATS_PER_BAR):
            notes.append(note(KICK, b0 + beat, 0.25, 110 + rng.randint(-4, 4)))
        # Clap/snare en el patrón dembow clásico: golpes en 1.5, 2.0, 3.0, 3.75 (aprox tresillo)
        for pos in (1.5, 2.0, 3.0, 3.75):
            notes.append(note(CLAP, b0 + pos, 0.2, 96 + rng.randint(-4, 4)))
        # Hats en corcheas
        b = 0.0
        while b < BEATS_PER_BAR:
            notes.append(note(CLOSED_HH, b0 + b, 0.2, 72 + rng.randint(-4, 4)))
            b += 0.5
    notes.sort(key=lambda n: (n["start_time"], n["pitch"]))
    return notes


def compose_bass(profile, chords, rng, spice, length=16.0):
    """Sub que toca el root de cada acorde con la síncopa del perreo.

    Reparte la progresión a lo largo de `length`: cada acorde dura compases iguales.
    Patrón por compás del acorde: golpe en 1 + golpe sincopado (síncopa de la card).
    """
    notes = []
    bars = _n_bars(length)
    n_chords = len(chords)
    bars_per_chord = max(1, bars // n_chords)
    sincopa = profile.get("firmas_ritmicas", {}).get("bass", {}).get("sincopa", 0.5)
    octave = 1  # sub grave: pitch_to_midi(pc, 1) cae en torno a MIDI 24-35
    for i, chord in enumerate(chords):
        root_pitch = _harmony.pitch_to_midi(chord["root"], octave)
        start_bar = i * bars_per_chord
        for bar in range(start_bar, start_bar + bars_per_chord):
            b0 = bar * BEATS_PER_BAR
            notes.append(note(root_pitch, b0 + 0.0, 0.5, 112 + rng.randint(-4, 4)))
            notes.append(note(root_pitch, b0 + 2.0 + sincopa, 0.5, 100 + rng.randint(-4, 4)))
    notes.sort(key=lambda n: (n["start_time"], n["pitch"]))
    return notes


def compose_chords(profile, chords, rng, spice, length=16.0):
    """Voicings de la progresión como plucks en el offbeat (corcheas 'and')."""
    notes = []
    bars = _n_bars(length)
    n_chords = len(chords)
    bars_per_chord = max(1, bars // n_chords)
    densidad = profile.get("firmas_ritmicas", {}).get("chords", {}).get("densidad", 0.5)
    octave = 4
    for i, chord in enumerate(chords):
        pitches = _harmony.voicing(chord, octave=octave, inversion=0)
        start_bar = i * bars_per_chord
        for bar in range(start_bar, start_bar + bars_per_chord):
            b0 = bar * BEATS_PER_BAR
            # plucks en los offbeats 1.5, 2.5, 3.5 (y 0.5 si densidad alta)
            offbeats = [0.5, 1.5, 2.5, 3.5] if densidad >= 0.5 else [1.5, 3.5]
            for off in offbeats:
                for p in pitches:
                    notes.append(note(p, b0 + off, 0.4, 84 + rng.randint(-4, 4)))
    notes.sort(key=lambda n: (n["start_time"], n["pitch"]))
    return notes


def _snap_to_scale(pitch, scale_pcs):
    """Sube `pitch` al semitono más cercano que pertenezca a la escala."""
    for delta in (0, 1, -1, 2, -2):
        if (pitch + delta) % 12 in scale_pcs:
            return pitch + delta
    return pitch


def _signature(profile, layer, nombre=None):
    for mov in profile.get("movimientos_firma", []):
        if mov.get("capa") == layer and (nombre is None or mov.get("nombre") == nombre):
            return mov
    return None


def compose_melody(profile, chords, rng, spice, length=16.0, tonic="D#", mode="eolico"):
    """Enfoque C: toma el movimiento_firma de melodía (contorno + ritmo), lo ancla a la
    escala/tono real y lo reparte por la progresión (anclado a la nota raíz de cada acorde)."""
    notes = []
    scale_pcs = set(_harmony.scale(tonic, mode))
    sig = _signature(profile, "melody")
    contorno = sig["contorno"] if sig else [0, -2, -3, -5]
    ritmo = sig["ritmo"] if sig else [0.5, 0.5, 0.5, 1.5]
    octave = 6  # registro agudo de campana (queda por encima de los acordes en octava 4)
    bars = _n_bars(length)
    n_chords = len(chords)
    bars_per_chord = max(1, bars // n_chords)
    for i, chord in enumerate(chords):
        anchor = _harmony.pitch_to_midi(chord["root"], octave)
        b0 = i * bars_per_chord * BEATS_PER_BAR
        t = 0.0
        for step, dur in zip(contorno, ritmo):
            pitch = _snap_to_scale(anchor + step, scale_pcs)
            notes.append(note(pitch, b0 + t, dur * 0.9, 90 + rng.randint(-4, 4)))
            t += dur
    notes.sort(key=lambda n: (n["start_time"], n["pitch"]))
    return notes


def humanize(notes, profile, rng):
    """Aplica swing (retrasa offbeats), jitter (micro-offset aleatorio) y velocity_random.

    Emulación determinística (micro-offsets); el groove nativo del Groove Pool es futuro.
    Modifica y devuelve la misma lista.
    """
    h = profile.get("humanizacion", {})
    swing = h.get("swing", 0.0)            # fracción de beat a retrasar el offbeat
    jitter = h.get("jitter", 0.0)          # +/- beats
    vel_rand = h.get("velocity_random", 0.0)
    for n in notes:
        frac = n["start_time"] % 1.0
        if abs(frac - 0.5) < 1e-6:         # offbeat de corchea
            n["start_time"] = round(n["start_time"] + swing * 0.5, 4)
        if jitter:
            n["start_time"] = round(max(0.0, n["start_time"] + rng.uniform(-jitter, jitter)), 4)
        if vel_rand:
            spread = int(vel_rand * 30)
            n["velocity"] = int(max(1, min(127, n["velocity"] + rng.randint(-spread, spread))))
    notes.sort(key=lambda n: (n["start_time"], n["pitch"]))
    return notes
