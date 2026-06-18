# Cadencia — Dirección Creativa & Referencias (candidato Sprint 2)

> ⚠️ **SUPERADO (2026-06-15)** por `2026-06-15-cadencia-epica-a-direccion-creativa-design.md`,
> que reorienta el enfoque tras la producción real de la Épica B (expandir generadores a las 4
> capas + motor armónico + estructura; enfoque C híbrido; rebanadas verticales; primer género
> reggaetón Feid). Este documento se conserva como referencia histórica del diseño conceptual.

**Fecha:** 2026-06-13
**Estado:** Diseño aprobado (brainstorming) — SUPERADO por el spec del 2026-06-15
**Relacionado:** `docs/superpowers/specs/2026-06-13-cadencia-sprint1-design.md` (L4 nace con el gancho)
**Referencias:** `guia_basica_de_producccion.md`, `docs/mcp-limitations.md`

---

## 1. Problema

Casi todos los beats del co-piloto salen **genéricos y con el mismo sonido**. La causa raíz
priorizada por el usuario es la **falta de dirección creativa**: el co-piloto decide "en el
vacío" y elige siempre la opción promedio/segura. No hay una intención estética que sesgue
y restrinja sus decisiones.

## 2. Objetivo

Dotar al co-piloto de **gusto propio + capacidad de ser dirigido** (modelo **híbrido** elegido
por el usuario). Toda generación y selección de sonido pasa a leer un **Brief Creativo**
estructurado, y un **dial de chispa** controla cuán arriesgada es la propuesta.

**Éxito (cualitativo):** dos pedidos iguales con seeds distintas producen beats **claramente
distintos** dentro del mismo estilo; subir la chispa produce decisiones audiblemente más
audaces; cargar una Style Card de un género nuevo (p.ej. reggaeton) hace que el co-piloto
produzca idiomáticamente sin más código.

## 3. Concepto central — el Brief Creativo

Objeto de intención que se interpone entre el usuario y cada decisión:

```
Brief Creativo = Style Card        (gusto base; obligatorio)
               + MIDI de referencia (semilla musical precisa; opcional)
               + brief conversacional corto (opcional)
               + nivel de CHISPA 0–3 (dial de riesgo; default 1)
```

**Modos de referencia priorizados (decisión del usuario):** Style Cards (markdown) + MIDI.
Audio (perfil de features con `librosa`) y brief-puro quedan fuera de v1 — el brief liviano
se cubre igual vía system prompt sin infraestructura.

## 4. Componentes (todo en el `.venv` del MCP server)

### 4.1 Biblioteca de Style Cards — `cadencia/styles/*.md`
Una ficha por estilo/sub-estilo (drill, trap, boombap, reggaeton…). **Esquema fijo** (front-matter
YAML + secciones markdown) para que sea legible por humano y parseable:

- `identidad` / tracks de referencia faro
- `bpm`: rango (min–max)
- `tono` / modos sugeridos (eólico, frigio, menor armónica…)
- `progresiones`: arquetipos por grados (de la guía §4)
- `firmas_ritmicas`: drill = caja al tiempo 4 + tresillos 3/4; trap = rolls; boombap = swing MPC + caja tarde (guía §5)
- `paleta_sonido`: **qué buscar en el browser** (términos de búsqueda, familias de kits/synths) — NO presets fijos, para forzar variedad
- `mezcla`: objetivos (low-end, sidechain, LUFS de §6–7)
- `movimientos_firma`: gestos que hacen reconocible el estilo
- `rangos_variacion`: qué parámetros pueden variar y cuánto (insumo del motor de variación)

### 4.2 Parser de Style Card
Markdown+YAML → **perfil estructurado** (dict/dataclass) que consumen los generadores.
Validación de esquema con mensajes claros.

### 4.3 Analizador de MIDI — `mido`
De un `.mid`: extrae **progresión de acordes** y **patrón rítmico** exactos, expresados en el
mismo vocabulario del perfil. Es el "brief preciso" que pisa los defaults de la card.

### 4.4 Ensamblador del Brief
Fusiona Style Card + MIDI + brief conversacional + chispa en **un solo perfil**.
Resolución de conflictos: **MIDI manda** sobre el default de la card; el brief conversacional
ajusta dentro de lo permitido.

### 4.5 Motor de Variación — el corazón de "la chispa"
`rng = Random(seed)` + `rangos_variacion` de la card + `spice`:
- `spice=0`: canónico del estilo (reproducible con seed).
- `spice=1–2`: variación dentro de rangos seguros + algún movimiento-firma.
- `spice=3`: empuja a los bordes del rango, más movimientos-firma, *wildcards* puntuales.
- Puede generar **N variantes** para comparar (cubre de paso el eje "proceso": explorar-y-curar).
- Los generadores L4 (drill/trap/boombap), que en Sprint 1 ya exponen
  `_compose(profile, rng, spice)`, **enchufan acá sin reescribirse**.

### 4.6 Comportamiento de proceso creativo (system prompt)
Sin esto, aunque existan las tools, el co-piloto vuelve a la mediana. El system prompt debe:
- **Comprometerse con una dirección** explícita antes de producir (nombrarla).
- **Narrar cada decisión en términos del Brief** ("elijo frigio porque la card pide hostilidad").
- **Proponer variantes** y ofrecer subir/bajar la chispa.
- **Tomar riesgos calculados** según el nivel de chispa.

## 5. Flujo de datos

```
pedido del usuario
  → Ensamblador arma el Brief (Style Card [+ MIDI] [+ brief] [+ chispa])
  → generadores/selectores leen el Brief
  → Motor de Variación produce 1..N variantes (seed + spice)
  → co-piloto ejecuta en Ableton y narra el porqué atado al Brief
  → usuario elige / pide iterar / mueve el dial de chispa
```

## 6. Manejo de errores

- Style Card mal formada → error de validación claro; fallback a defaults del género (no romper).
- MIDI ilegible/vacío → avisar y seguir solo con la card.
- Seed reproducible: misma seed + mismo brief → mismo resultado (testeable y permite "guardame esa variante").
- Género sin Style Card → el co-piloto lo dice y ofrece crear una card mínima.

## 7. Testing / validación

- **Variación:** misma tool, dos seeds → patrones distintos (assert de diferencia).
- **Reproducibilidad:** misma seed + mismo brief → idéntico (assert de igualdad).
- **Chispa monótona:** a mayor `spice`, mayor "distancia" al patrón canónico (métrica simple de divergencia).
- **Style Card nueva:** agregar `reggaeton.md` y verificar que el generador produce dembow sin tocar código.
- **MIDI:** cargar un `.mid` conocido y verificar que la progresión extraída es correcta.

## 8. Dependencias nuevas (en el `.venv`, no en el Python embebido de Ableton)
- `mido` (análisis MIDI). `librosa`/`essentia` **no** en v1 (audio diferido).

## 9. Alcance y secuencia

- **Sprint 1 (ya):** L4 nace con `seed`/`spice` y el contrato `_compose(profile, rng, spice)`.
- **Sprint 2 (este spec):** Style Cards + parser + Ensamblador + Motor de Variación + MIDI + system prompt creativo.
- **Diferido:** referencia por **audio** (perfil con `librosa`) y por **links** (poco fiable).

## 10. Conexión con las otras vetas
- **Timbre/"mismo sonido"** (otro eje de genericidad) se aborda parcialmente vía `paleta_sonido`
  de la Style Card (búsquedas variadas en el browser) + L1 (diseño de sonido en racks anidados).
  El diseño de sonido profundo puede ser su propio mini-spec más adelante.
- **Capa pedagógica:** la `explanation` de los generadores y la narración del Brief son su semilla.

## 11. Archivos previstos

| Archivo | Rol |
|---|---|
| `cadencia/styles/*.md` | Biblioteca de Style Cards (drill, trap, boombap, reggaeton…) |
| `cadencia/styles/schema.md` | Documentación del esquema de Style Card |
| `cadencia/creative/style_loader.py` | Parser de Style Card → perfil |
| `cadencia/creative/midi_reference.py` | Analizador de MIDI (`mido`) |
| `cadencia/creative/brief.py` | Ensamblador del Brief Creativo |
| `cadencia/creative/variation.py` | Motor de Variación (seed + spice + rangos) |
| `cadencia/prompts/system_prompt.md` | Componente de proceso creativo |
| `MCP_Server/server.py` | Generadores L4 leyendo el Brief; tools de carga de referencia |
