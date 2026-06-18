# Épica A — Rebanada 1 (Reggaetón Feid end-to-end) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Generar un beat completo de reggaetón/perreo estilo Feid (batería + bajo + acordes + melodía) por un pipeline determinístico dirigido por una Style Card, y armarlo en estructura con L7 — sin componer notas ad-hoc.

**Architecture:** Lógica de composición PURA en `cadencia/creative/` (motor armónico + composers por capa, sin dependencias de Ableton), dirigida por datos desde una Style Card (`cadencia/styles/reggaeton_feid.md`). `MCP_Server/server.py` expone tools que devuelven notas + paleta + mezcla; el co-piloto orquesta Ableton (browser, L1/L2/L7). Enfoque C: motor teórico + `movimientos_firma` curados para la melodía.

**Tech Stack:** Python 3.12 (`.venv` del MCP server), PyYAML (parseo de front-matter), pytest (tests). Sin dependencias nuevas en el Python embebido de Ableton.

**Nota git:** el proyecto no está bajo git. Los pasos "Commit" son checkpoints opcionales; si quieres historial corre `git init` antes de empezar. Si no usas git, omite esos pasos.

**Spec:** `docs/superpowers/specs/2026-06-15-cadencia-epica-a-direccion-creativa-design.md`

**Comandos base (desde la raíz del proyecto `c:\Users\muril\Desktop\Proyecto ableton`):**
- Python del venv: `ableton-mcp/.venv/Scripts/python`
- Tests: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests -v`

---

### Task 0: Setup del paquete y dependencias

**Files:**
- Create: `cadencia/__init__.py`
- Create: `cadencia/creative/__init__.py`
- Create: `cadencia/tests/__init__.py`
- Create: `cadencia/tests/conftest.py`

- [ ] **Step 1: Crear los paquetes**

Crear los tres `__init__.py` vacíos (`cadencia/__init__.py`, `cadencia/creative/__init__.py`, `cadencia/tests/__init__.py`).

- [ ] **Step 2: conftest.py para que `cadencia` sea importable**

`cadencia/tests/conftest.py`:

```python
import os
import sys

# Hace importable el paquete `cadencia` corriendo pytest desde la raíz del proyecto.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
```

- [ ] **Step 3: Instalar pytest y PyYAML en el venv**

Run: `ableton-mcp/.venv/Scripts/python -m pip install pytest pyyaml`
Expected: instala (o "already satisfied").

- [ ] **Step 4: Verificar pytest corre**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests -v`
Expected: "no tests ran" (sin error de colección).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/__init__.py cadencia/creative/__init__.py cadencia/tests/__init__.py cadencia/tests/conftest.py
git commit -m "chore: scaffold cadencia.creative package + pytest"
```

---

### Task 1: harmony.py — escalas y notas

**Files:**
- Create: `cadencia/creative/harmony.py`
- Test: `cadencia/tests/test_harmony.py`

- [ ] **Step 1: Test que falla**

`cadencia/tests/test_harmony.py`:

```python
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
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_harmony.py -v`
Expected: FAIL ("module has no attribute 'note_to_semitone'").

- [ ] **Step 3: Implementación mínima**

`cadencia/creative/harmony.py`:

```python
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
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_harmony.py -v`
Expected: PASS (2 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/harmony.py cadencia/tests/test_harmony.py
git commit -m "feat(harmony): note_to_semitone + scale (modes)"
```

---

### Task 2: harmony.py — progresión de grados romanos a acordes

**Files:**
- Modify: `cadencia/creative/harmony.py`
- Test: `cadencia/tests/test_harmony.py`

- [ ] **Step 1: Test que falla**

Añadir a `cadencia/tests/test_harmony.py`:

```python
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
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_harmony.py -v`
Expected: FAIL ("no attribute 'progression_to_chords'").

- [ ] **Step 3: Implementación mínima**

Añadir a `cadencia/creative/harmony.py`:

```python
# Grado romano -> índice de grado (0-based). La MAYÚSCULA = tríada mayor, minúscula = menor.
_ROMAN_INDEX = {"i": 0, "ii": 1, "iii": 2, "iv": 3, "v": 4, "vi": 5, "vii": 6}

# Intervalos de tríada por calidad (en semitonos desde el root).
_TRIAD = {"maj": [0, 4, 7], "min": [0, 3, 7]}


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
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_harmony.py -v`
Expected: PASS (4 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/harmony.py cadencia/tests/test_harmony.py
git commit -m "feat(harmony): progression_to_chords (roman numerals)"
```

---

### Task 3: harmony.py — voicing a pitches MIDI reales

**Files:**
- Modify: `cadencia/creative/harmony.py`
- Test: `cadencia/tests/test_harmony.py`

- [ ] **Step 1: Test que falla**

Añadir a `cadencia/tests/test_harmony.py`:

```python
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
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_harmony.py -v`
Expected: FAIL ("no attribute 'voicing'").

- [ ] **Step 3: Implementación mínima**

Añadir a `cadencia/creative/harmony.py`:

```python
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
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_harmony.py -v`
Expected: PASS (6 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/harmony.py cadencia/tests/test_harmony.py
git commit -m "feat(harmony): voicing + pitch_to_midi"
```

---

### Task 4: Style Card de reggaetón Feid + doc de esquema

**Files:**
- Create: `cadencia/styles/reggaeton_feid.md`
- Create: `cadencia/styles/schema.md`

- [ ] **Step 1: Crear la Style Card**

`cadencia/styles/reggaeton_feid.md` (front-matter YAML exactamente como en el spec §5):

```markdown
---
id: reggaeton_feid
nombre: "Reggaetón / Perreo melódico (estilo Feid)"
faro: ["Feid — Nieve", "Feid — Ferxxo 100"]
bpm: { min: 118, max: 124, default: 120 }
tono: { default: "D#m", relativos: ["F# maj"] }
modos: ["eolico", "menor_armonica"]
progresiones:
  - { nombre: "perreo_oscuro", grados: ["i", "VI", "III", "VII"], compases: 4 }
  - { nombre: "tension",       grados: ["i", "iv", "VI", "V"],     compases: 4 }
firmas_ritmicas:
  drums:  { patron: "dembow", kick: "4-on-floor-tinte-techhouse", clap: "tresillo_dembow" }
  bass:   { patron: "sub_sigue_root", sincopa: 0.5, slides: true }
  chords: { ritmo: "plucks_offbeat", densidad: 0.5 }
  melody: { registro: "agudo_campana", densidad: 0.4 }
paleta_sonido:
  bass:   ["sub", "808", "deep bass"]
  chords: ["pluck", "reverb keys", "bell"]
  melody: ["bell", "music box", "airy lead", "pluck"]
  drums:  ["dembow kit", "reggaeton perc", "clap"]
mezcla:
  sidechain: { device: "Compressor", source: "kick", target: "bass" }
  sub_mono:  { device: "Utility", bass_mono: true, freq_hz: 120 }
  reverb_melodia: "alto"
humanizacion: { swing: 0.15, jitter: 0.05, velocity_random: 0.30 }
movimientos_firma:
  - { capa: "melody", nombre: "campana_descendente", contorno: [0, -2, -3, -5], ritmo: [0.5, 0.5, 0.5, 1.5] }
  - { capa: "bass",   nombre: "octava_previa_al_1", gesto: "salto_de_octava_antes_del_downbeat" }
rangos_variacion:
  melody: { transposicion_motivo: [-2, 2], densidad: [0.3, 0.6] }
  chords: { inversion: [0, 2], densidad: [0.4, 0.7] }
  drums:  { ghost_notes: [0.0, 0.4], rolls: [0.0, 0.3] }
estructura:
  intro: { compases: 8,  energia: "baja",  drums: false, bass: false,   chords: true,  melody: false }
  verso: { compases: 16, energia: "media", drums: true,  bass: "plano", chords: true,  melody: true }
  coro:  { compases: 8,  energia: "alta",  drums: true,  bass: "slides", chords: true,  melody: true }
  drop:  { compases: 8,  energia: "alta",  drums: true,  bass: "slides", chords: false, melody: true }
---

# Reggaetón / Perreo melódico (estilo Feid)

Perreo electrónico/club (no dembow clásico de ~92): 120 BPM con tinte tech-house, sub profundo,
plucks/campanas con reverb, tono menor, romántico-melancólico ("Ferxxo sound").

## Identidad

Faro: "Nieve" (120 BPM, F# maj / D#m). Oscuro y bailable; la melodía vive en campanas/plucks
agudos con mucho reverb; el sub manda en el low-end con sidechain al kick.
```

- [ ] **Step 2: Crear el doc del esquema**

`cadencia/styles/schema.md`: documentar cada campo del front-matter (id, nombre, faro, bpm, tono, modos, progresiones, firmas_ritmicas, paleta_sonido, mezcla, humanizacion, movimientos_firma, rangos_variacion, estructura), con tipo, ejemplo y si es obligatorio. Incluir la lista de modos válidos (eolico, menor_armonica, frigio, dorico, jonico) y la convención de grados romanos (MAYÚSCULA=mayor, minúscula=menor).

- [ ] **Step 3: Commit (checkpoint)**

```bash
git add cadencia/styles/reggaeton_feid.md cadencia/styles/schema.md
git commit -m "feat(styles): reggaeton_feid Style Card + schema doc"
```

---

### Task 5: style_loader.py — parsear front-matter, validar, fallback

**Files:**
- Create: `cadencia/creative/style_loader.py`
- Test: `cadencia/tests/test_style_loader.py`

- [ ] **Step 1: Test que falla**

`cadencia/tests/test_style_loader.py`:

```python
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
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_style_loader.py -v`
Expected: FAIL ("no module named ... style_loader").

- [ ] **Step 3: Implementación mínima**

`cadencia/creative/style_loader.py`:

```python
"""Carga y valida Style Cards (Markdown con front-matter YAML) -> perfil (dict)."""

import os
import yaml

STYLES_DIR = os.path.join(os.path.dirname(__file__), "..", "styles")

REQUIRED_FIELDS = ["id", "nombre", "tono", "modos", "progresiones",
                   "firmas_ritmicas", "paleta_sonido", "estructura"]


def _card_path(card_id):
    return os.path.normpath(os.path.join(STYLES_DIR, card_id + ".md"))


def _split_front_matter(text):
    """Devuelve el bloque YAML entre los dos '---' iniciales."""
    if not text.startswith("---"):
        raise ValueError("La Style Card no empieza con front-matter '---'")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError("Front-matter mal cerrado (faltan los '---')")
    return parts[1]


def list_cards():
    """IDs de las Style Cards disponibles (nombres de archivo sin .md)."""
    folder = os.path.normpath(STYLES_DIR)
    out = []
    for fname in os.listdir(folder):
        if fname.endswith(".md") and fname != "schema.md":
            out.append(fname[:-3])
    return sorted(out)


def validate(profile):
    """Lista de mensajes de error (vacía = válido)."""
    errors = []
    for field in REQUIRED_FIELDS:
        if field not in profile:
            errors.append("Falta el campo obligatorio: '%s'" % field)
    return errors


def load(card_id):
    """Carga una Style Card por id -> perfil dict. Lanza si no existe o es inválida."""
    path = _card_path(card_id)
    if not os.path.exists(path):
        raise FileNotFoundError("No existe la Style Card: %s" % card_id)
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    profile = yaml.safe_load(_split_front_matter(text)) or {}
    errors = validate(profile)
    if errors:
        raise ValueError("Style Card inválida (%s): %s" % (card_id, "; ".join(errors)))
    return profile
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_style_loader.py -v`
Expected: PASS (4 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/style_loader.py cadencia/tests/test_style_loader.py
git commit -m "feat(creative): style_loader (parse + validate + list)"
```

---

### Task 6: composers.py — helpers y compose_drums (dembow)

**Files:**
- Create: `cadencia/creative/composers.py`
- Test: `cadencia/tests/test_composers.py`

- [ ] **Step 1: Test que falla**

`cadencia/tests/test_composers.py`:

```python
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
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py -v`
Expected: FAIL ("no module named ... composers").

- [ ] **Step 3: Implementación mínima**

`cadencia/creative/composers.py`:

```python
"""Composers por capa de Cadencia (PUROS, sin Ableton).

Cada compose_* recibe (profile, harmony_chords, rng, spice, length) y devuelve notas
{pitch, start_time, duration, velocity, mute} en beats. Dirigidos por la Style Card.
"""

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
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py -v`
Expected: PASS (3 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/composers.py cadencia/tests/test_composers.py
git commit -m "feat(composers): note helper + compose_drums (dembow)"
```

---

### Task 7: composers.py — compose_bass (sub sigue la progresión)

**Files:**
- Modify: `cadencia/creative/composers.py`
- Test: `cadencia/tests/test_composers.py`

- [ ] **Step 1: Test que falla**

Añadir a `cadencia/tests/test_composers.py`:

```python
def test_compose_bass_follows_chord_roots():
    profile = _profile()
    chords = harmony.progression_to_chords(["i", "VI", "III", "VII"], "D#", "eolico")
    notes = composers.compose_bass(profile, chords, rng=random.Random(1), spice=0, length=16.0)
    assert len(notes) > 0
    # La primera nota del bajo debe estar en la pitch-class del root del primer acorde (i = D#, pc 3)
    assert notes[0]["pitch"] % 12 == chords[0]["root"]
    # Bajo en registro grave (debajo de C3=48)
    assert all(n["pitch"] < 48 for n in notes)
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py::test_compose_bass_follows_chord_roots -v`
Expected: FAIL ("no attribute 'compose_bass'").

- [ ] **Step 3: Implementación mínima**

Añadir a `cadencia/creative/composers.py` (importar harmony al inicio del archivo):

```python
from cadencia.creative import harmony as _harmony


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
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py -v`
Expected: PASS (4 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/composers.py cadencia/tests/test_composers.py
git commit -m "feat(composers): compose_bass (sub sigue roots)"
```

---

### Task 8: composers.py — compose_chords (voicings de plucks)

**Files:**
- Modify: `cadencia/creative/composers.py`
- Test: `cadencia/tests/test_composers.py`

- [ ] **Step 1: Test que falla**

Añadir a `cadencia/tests/test_composers.py`:

```python
def test_compose_chords_voices_progression():
    profile = _profile()
    chords = harmony.progression_to_chords(["i", "VI", "III", "VII"], "D#", "eolico")
    notes = composers.compose_chords(profile, chords, rng=random.Random(1), spice=0, length=16.0)
    assert len(notes) > 0
    # Las notas del primer acorde deben pertenecer a sus chord_tones (pitch-class)
    first_chord_pcs = set(chords[0]["chord_tones"])
    early = [n for n in notes if n["start_time"] < 4.0]
    assert all(n["pitch"] % 12 in first_chord_pcs for n in early)
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py::test_compose_chords_voices_progression -v`
Expected: FAIL ("no attribute 'compose_chords'").

- [ ] **Step 3: Implementación mínima**

Añadir a `cadencia/creative/composers.py`:

```python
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
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py -v`
Expected: PASS (5 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/composers.py cadencia/tests/test_composers.py
git commit -m "feat(composers): compose_chords (voicings offbeat)"
```

---

### Task 9: composers.py — compose_melody (movimiento_firma anclado al tono)

**Files:**
- Modify: `cadencia/creative/composers.py`
- Test: `cadencia/tests/test_composers.py`

- [ ] **Step 1: Test que falla**

Añadir a `cadencia/tests/test_composers.py`:

```python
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
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py::test_compose_melody_uses_signature_and_scale -v`
Expected: FAIL ("no attribute 'compose_melody'").

- [ ] **Step 3: Implementación mínima**

Añadir a `cadencia/creative/composers.py`:

```python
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
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py -v`
Expected: PASS (7 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/composers.py cadencia/tests/test_composers.py
git commit -m "feat(composers): compose_melody (signature lick anchored to key)"
```

---

### Task 10: composers.py — humanize (swing/jitter/velocity emulados)

**Files:**
- Modify: `cadencia/creative/composers.py`
- Test: `cadencia/tests/test_composers.py`

- [ ] **Step 1: Test que falla**

Añadir a `cadencia/tests/test_composers.py`:

```python
def test_humanize_shifts_offbeats_and_is_reproducible():
    profile = _profile()
    base = [composers.note(42, 0.0, 0.2, 80), composers.note(42, 0.5, 0.2, 80)]
    out_a = composers.humanize(list(base), profile, rng=random.Random(2))
    out_b = composers.humanize(list(base), profile, rng=random.Random(2))
    assert out_a == out_b                       # reproducible con misma seed
    # el offbeat (0.5) se desplaza por el swing; el downbeat (0.0) no
    assert out_a[0]["start_time"] == 0.0
    assert out_a[1]["start_time"] != 0.5
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py::test_humanize_shifts_offbeats_and_is_reproducible -v`
Expected: FAIL ("no attribute 'humanize'").

- [ ] **Step 3: Implementación mínima**

Añadir a `cadencia/creative/composers.py`:

```python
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
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_composers.py -v`
Expected: PASS (8 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/composers.py cadencia/tests/test_composers.py
git commit -m "feat(composers): humanize (swing/jitter/velocity)"
```

---

### Task 11: generate_section — orquestador puro de capas por sección

**Files:**
- Create: `cadencia/creative/section.py`
- Test: `cadencia/tests/test_section.py`

- [ ] **Step 1: Test que falla**

`cadencia/tests/test_section.py`:

```python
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
```

- [ ] **Step 2: Correr y ver que falla**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_section.py -v`
Expected: FAIL ("no module named ... section").

- [ ] **Step 3: Implementación mínima**

`cadencia/creative/section.py`:

```python
"""Orquestador PURO: arma todas las capas activas de una sección segun la Style Card."""

import random

from cadencia.creative import style_loader, harmony, composers

# Modo por defecto al interpretar el tono "Xm".
_DEFAULT_MODE = "eolico"


def _parse_key(key, profile):
    """'D#m' -> ('D#', 'eolico'); usa el default de la card si key es None."""
    if not key:
        key = profile["tono"]["default"]
    key = key.strip()
    if key.endswith("m"):
        return key[:-1], _DEFAULT_MODE
    return key, "jonico"


def generate_section(style_id, section_name, key=None, seed=None, spice=0):
    """Devuelve notas por capa activa + paleta + mezcla para una sección."""
    profile = style_loader.load(style_id)
    estructura = profile["estructura"]
    if section_name not in estructura:
        raise ValueError("Sección desconocida: %r (disponibles: %s)"
                         % (section_name, ", ".join(estructura)))
    sec = estructura[section_name]
    tonic, mode = _parse_key(key, profile)
    rng = random.Random(seed)

    prog = profile["progresiones"][0]["grados"]
    chords = harmony.progression_to_chords(prog, tonic, mode)
    length = sec["compases"] * composers.BEATS_PER_BAR

    layers = {}
    if sec.get("drums"):
        layers["drums"] = composers.humanize(
            composers.compose_drums(profile, rng, spice, length=length), profile, rng)
    if sec.get("bass"):
        layers["bass"] = composers.compose_bass(profile, chords, rng, spice, length=length)
    if sec.get("chords"):
        layers["chords"] = composers.compose_chords(profile, chords, rng, spice, length=length)
    if sec.get("melody"):
        layers["melody"] = composers.compose_melody(
            profile, chords, rng, spice, length=length, tonic=tonic, mode=mode)

    return {
        "style_id": style_id,
        "section": section_name,
        "bpm": profile["bpm"]["default"],
        "key": "%s%s" % (tonic, "m" if mode != "jonico" else ""),
        "length_beats": length,
        "layers": layers,
        "paleta_sonido": profile["paleta_sonido"],
        "mezcla": profile["mezcla"],
    }
```

- [ ] **Step 4: Correr y ver que pasa**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests/test_section.py -v`
Expected: PASS (3 tests).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add cadencia/creative/section.py cadencia/tests/test_section.py
git commit -m "feat(creative): generate_section orchestrator"
```

---

### Task 12: Tools MCP en server.py

**Files:**
- Modify: `ableton-mcp/MCP_Server/server.py` (añadir al final de la sección de tools, antes de `main`)
- Test: `cadencia/tests/test_section.py` (las tools delegan en `section`/`style_loader`, ya cubiertos)

- [ ] **Step 1: Verificar import path del server hacia `cadencia`**

Run: `ableton-mcp/.venv/Scripts/python -c "import sys, os; sys.path.insert(0, os.path.abspath('.')); from cadencia.creative import section; print('ok')"`
Expected: imprime `ok` (corriendo desde la raíz del proyecto).

- [ ] **Step 2: Añadir las tools a server.py**

Cerca de los imports de `server.py`, asegurar que la raíz del proyecto esté en `sys.path` y luego importar:

```python
import os as _os
import sys as _sys
_PROJ_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(__file__), "..", ".."))
if _PROJ_ROOT not in _sys.path:
    _sys.path.insert(0, _PROJ_ROOT)
from cadencia.creative import style_loader as _style_loader
from cadencia.creative import section as _section
```

Añadir las tools (junto a las demás `@mcp.tool()`):

```python
@mcp.tool()
def list_style_cards(ctx: Context) -> str:
    """List the available Cadencia Style Cards (genre recipes for the Dirección Creativa engine)."""
    try:
        return json.dumps({"style_cards": _style_loader.list_cards()}, indent=2)
    except Exception as e:
        logger.error(f"Error listing style cards: {str(e)}")
        return f"Error listing style cards: {str(e)}"


@mcp.tool()
def get_style_card(ctx: Context, style_id: str) -> str:
    """Get the full parsed profile of a Style Card by id (bpm, tono, progresiones, paleta, etc.)."""
    try:
        return json.dumps(_style_loader.load(style_id), indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error loading style card: {str(e)}")
        return f"Error loading style card: {str(e)}"


@mcp.tool()
def generate_section(ctx: Context, style_id: str, section: str,
                     key: str = None, seed: int = None, spice: int = 0) -> str:
    """Generate all active layers (drums/bass/chords/melody) for one song section, driven by a
    Style Card. Returns per-layer MIDI notes (in beats) plus the sound-palette search terms and
    the mix directives (sidechain/sub-mono) for the co-pilot to orchestrate in Ableton.

    Parameters:
    - style_id: id of the Style Card (see list_style_cards)
    - section: 'intro' | 'verso' | 'coro' | 'drop' (which layers are active comes from the card)
    - key: key like 'D#m' (default: the card's default)
    - seed: int for reproducibility (same seed + card -> same notes)
    - spice: 0-3 chispa dial (0 = canonical; full variation arrives in slice 2)
    """
    try:
        result = _section.generate_section(style_id, section, key=key, seed=seed, spice=spice)
        return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error generating section: {str(e)}")
        return f"Error generating section: {str(e)}"
```

- [ ] **Step 3: Verificar que server.py compila**

Run: `ableton-mcp/.venv/Scripts/python -m py_compile ableton-mcp/MCP_Server/server.py`
Expected: sin salida (compila).

- [ ] **Step 4: Verificar que la suite completa sigue verde**

Run: `ableton-mcp/.venv/Scripts/python -m pytest cadencia/tests -v`
Expected: PASS (todos).

- [ ] **Step 5: Commit (checkpoint)**

```bash
git add ableton-mcp/MCP_Server/server.py
git commit -m "feat(server): list_style_cards / get_style_card / generate_section tools"
```

---

### Task 13: Subcomando de integración `t-creative` en spike_client.py

**Files:**
- Modify: `cadencia/spike/spike_client.py` (añadir subcomando)

- [ ] **Step 1: Leer el patrón de subcomandos existente**

Abrir `cadencia/spike/spike_client.py` y localizar cómo despacha subcomandos (t1/t2/...). Replicar el patrón para `t-creative`.

- [ ] **Step 2: Añadir el subcomando `t-creative`**

Añadir una función que NO requiere Ableton (prueba el pipeline puro) y la entrada en el dispatch:

```python
def t_creative():
    """Prueba el pipeline de Dirección Creativa sin Ableton: genera una sección y la imprime."""
    import os, sys
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
    from cadencia.creative import section as _section
    res = _section.generate_section("reggaeton_feid", "verso", key="D#m", seed=1, spice=0)
    print("Estilo:", res["style_id"], "| sección:", res["section"], "| key:", res["key"],
          "| bpm:", res["bpm"])
    for layer, notes in res["layers"].items():
        print("  %-7s %3d notas" % (layer, len(notes)))
    assert res["layers"]["drums"], "drums vacío"
    assert res["layers"]["melody"], "melody vacío"
    print("t-creative OK")
```

Y en el dispatch de subcomandos añadir: `"t-creative": t_creative` (o el `elif cmd == "t-creative": t_creative()` según el patrón del archivo).

- [ ] **Step 3: Correr el subcomando**

Run: `ableton-mcp/.venv/Scripts/python cadencia/spike/spike_client.py t-creative`
Expected: imprime las capas con su conteo de notas y `t-creative OK`.

- [ ] **Step 4: Commit (checkpoint)**

```bash
git add cadencia/spike/spike_client.py
git commit -m "test(spike): t-creative integration subcommand"
```

---

### Task 14: E2E vivo — producir el beat Feid (manual, con Ableton)

**Files:** ninguno (orquestación por MCP; requiere recargar el MCP server para ver las tools nuevas).

- [ ] **Step 1: Recargar el MCP server**

Como `server.py` cambió, reiniciar Claude Code (o el cliente MCP) para que aparezcan `list_style_cards`, `get_style_card`, `generate_section`. NO requiere reiniciar Ableton (no se tocó el Remote Script).

- [ ] **Step 2: Preparar el proyecto en Ableton**

Crear un proyecto nuevo a 120 BPM. Crear 4 pistas MIDI: Drums, Bass, Chords, Melody (o dejar que el co-piloto las cree).

- [ ] **Step 3: Generar y montar las escenas**

Por cada sección (intro/verso/coro/drop): llamar `generate_section("reggaeton_feid", <section>, key="D#m", seed=1)`; por cada capa activa buscar un instrumento con los términos de `paleta_sonido` (browser), cargarlo, crear un clip de Session y `add_notes_to_clip`. (Una escena por sección.)

- [ ] **Step 4: Aplicar la mezcla (L1/L2)**

- Cargar un **Compressor** nativo en la pista Bass; `set_sidechain_source(track=Bass, device, source="Drums")`, enable=True (L2).
- Cargar un **Utility** nativo al final de la cadena del Bass y activar Bass Mono a 120 Hz (L1, vía device parameter).

- [ ] **Step 5: Armar la estructura (L7)**

Con `clear_arrangement` + `create_arrangement_clip`, colocar las escenas en la timeline según `estructura` (intro 0–8 compases, verso, coro, drop). Confirmar con `get_arrangement_clips`. (Opcional: envolver todo en `begin_undo_group`/`end_undo_group` — L5.)

- [ ] **Step 6: Escuchar y validar criterios**

Reproducir. Validar los criterios de éxito del spec §12: armonía coherente en D#m, melodía con identidad (lick de campana), timbre desde paleta, suena "perreo Feid". Registrar el resultado en `progress.md`.

- [ ] **Step 7: Commit (checkpoint)**

```bash
git add progress.md
git commit -m "docs: E2E reggaeton Feid beat — resultado rebanada 1"
```

---

## Notas de ejecución

- **Orden:** Tasks 1–3 (harmony) → 4 (card) → 5 (loader) → 6–10 (composers) → 11 (section) → 12 (tools) → 13 (integración) → 14 (E2E). Cada una deja tests verdes.
- **Reproducibilidad:** todas las funciones de composición toman `rng`/`seed`; los tests de igualdad (Tasks 6, 9, 11) lo blindan.
- **Sin dependencias del Remote Script:** la rebanada 1 NO toca `AbletonMCP_Remote_Script/__init__.py`, así que NO requiere reiniciar Ableton (solo recargar el MCP server por el cambio en `server.py`, Task 14 Step 1).
- **Diferido a rebanada 2:** que `spice` 1–3 module de verdad cada capa vía `rangos_variacion`, y el `system_prompt.md`. La rebanada 1 deja el contrato listo (spice se pasa pero a 0 = canónico).
