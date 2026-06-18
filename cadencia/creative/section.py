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
