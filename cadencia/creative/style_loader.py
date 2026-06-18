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
