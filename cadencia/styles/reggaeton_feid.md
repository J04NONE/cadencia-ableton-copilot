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
