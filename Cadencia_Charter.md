# Proyecto "Cadencia" — Especificación de Sprint 0

> Co-piloto de producción musical con IA que actúa contigo en Ableton Live en tiempo real, narra cada decisión en lenguaje llano, y te enseña mientras co-produces.
> *("Cadencia" es un nombre de trabajo: doble sentido de cadencia musical y cadencia de aprendizaje/sprints. Renómbralo cuando quieras.)*
>
> **Nota de pivot (2026-06-11).** Este charter fue reescrito tras el brainstorming de Sprint 0. La visión original era un *tutor Socrático de solo-lectura* (observa y guía, no ejecuta). La visión validada es un **co-piloto activo**: el AI ejecuta acciones en el DAW inmediatamente y el usuario ve los cambios en tiempo real. La capa pedagógica se mantiene como **narración de decisiones**, no como restricción de acciones. Detalle técnico en [docs/superpowers/specs/2026-06-11-cadencia-sprint0-design.md](docs/superpowers/specs/2026-06-11-cadencia-sprint0-design.md).

---

## 1. Project Charter (una página)

**Problema.** La curva de aprendizaje de un DAW como Ableton es brutal para un principiante total: decenas de pantallas, vistas, botones y conceptos (Session vs Arrangement, MIDI vs audio, dispositivos, cuantización) que los tutoriales de YouTube asumen ya conocidos. El principiante se pierde antes de hacer su primer beat y abandona.

**Usuario objetivo.** Persona sin experiencia musical técnica que abre Ableton por primera vez (o lleva pocas horas) y quiere aprender *haciendo y observando*, no viendo videos pasivamente. Puede tener experiencia en ingeniería de software — los conceptos de programación son un puente válido.

**Propuesta de valor.** Un co-piloto que **co-produce contigo en tiempo real**: entiende tus intenciones en lenguaje natural, actúa en el DAW inmediatamente, y explica cada decisión mientras la ejecuta. Tú y el AI trabajan la misma sesión simultáneamente — aprendes observando lo que hace, preguntando por qué, y modificando lo que el AI crea.

**Diferenciador (clave).** El control de Ableton por IA *ya existe* y está maduro (varios MCP públicos: `ahujasid/ableton-mcp`, `uisato/ableton-mcp-extended`, `jpoindexter/ableton-mcp` con 200+ tools). **Nadie compite bien en la capa de co-producción pedagógica.** Tu producto NO es "otro MCP de control" — es el cerebro que decide *qué* hacer musicalmente y *cómo explicarlo* a un principiante. Esa es tu IP.

**Filosofía rectora.** *La IA actúa y enseña narrando.* El co-piloto ejecuta lo que pides y, en el mismo movimiento, explica su criterio musical en lenguaje llano. Aprendes por inmersión: ves la acción, entiendes el porqué, y puedes intervenir o pedir algo distinto. La generación bajo instrucción explícita está permitida y es el corazón del producto; lo que queda fuera es la generación autónoma *sin que el usuario lo pida*.

**Métrica de éxito (North Star).** Un aprendiz total co-produce "mi primer beat" (tempo + pista de batería + un patrón + un bajo) **en una sola sesión, dictándole al co-piloto en lenguaje natural y entendiendo qué pasó en cada paso**.

**Métricas de apoyo.** Tiempo desde comando hasta acción visible (latencia) · nº de acciones que el AI ejecuta correctamente a la primera · % de decisiones del AI que el usuario entiende sin pedir aclaración extra (calidad de la narración) · nº de veces que el usuario modifica lo que el AI hizo (señal de co-producción real, no consumo pasivo).

**Fuera de alcance (explícito — tu mejor defensa contra el scope creep):**
- Generación **autónoma** de música sin instrucción del usuario (el AI no "se pone a producir solo").
- UI/front-end propio (en Sprint 0 se usa Claude Desktop / Claude Code CLI como shell).
- Multiusuario, cuentas, gamificación, ranking.
- Soporte a otros DAWs.
- Construir el bridge de control MCP desde cero (se reusa `jpoindexter/ableton-mcp`).

**Supuestos y riesgos.**
- **R1 (crítico):** que `jpoindexter/ableton-mcp` exponga *suficientes tools de escritura* para co-producir de verdad (crear pistas, cargar instrumentos, dibujar notas, ajustar tempo). → Es el spike del sprint.
- **R2:** que el AI mantenga buen criterio musical y narre con claridad sin abrumar. → Mitiga con system prompt + lección estructurada (post-spike).
- **R3:** latencia entre el comando y la acción visible en Ableton. Si se siente lento, se rompe la sensación de co-producción. → Validar en el spike (objetivo ≤ 3 s).
- **R4:** que el Max for Live device y el .venv conecten de forma estable en Windows 11. → Validar en el spike.

---

## 2. Requisitos

### 2.1 Historias de usuario (priorizadas con MoSCoW)

**Épica A — Lectura de estado**
- **`MUST` HU-A1.** Como aprendiz total, quiero preguntarle al co-piloto qué hay en mi sesión ahora mismo, para orientarme.
  - *Criterio de aceptación:* dado que abro Ableton en cualquier estado, cuando pregunto "¿qué tengo en la sesión?", el co-piloto lee el estado real (pistas, tempo, vista) y lo describe en lenguaje llano, sin jerga.

**Épica B — Acción por comando en lenguaje natural**
- **`MUST` HU-B1.** Como aprendiz, quiero pedir una acción en lenguaje natural y que el co-piloto la ejecute en el DAW de inmediato, para co-producir sin saber los menús.
  - *Criterio:* digo "crea una pista MIDI llamada Bajo"; el co-piloto crea la pista en Ableton en < 3 s y confirma narrando qué hizo.
- **`MUST` HU-B2.** Como aprendiz, quiero pedir una acción compuesta ("un beat de 90bpm con kick") y que el co-piloto la ejecute completa, para arrancar rápido.
  - *Criterio:* el co-piloto ajusta tempo, crea la pista, carga el instrumento y dibuja el patrón; luego narra cada sub-acción y por qué.

**Épica C — Narración pedagógica**
- **`MUST` HU-C1.** Como aprendiz, quiero que el co-piloto explique *por qué* tomó cada decisión musical mientras la ejecuta, para entender y aprender.
  - *Criterio:* tras cada acción, el co-piloto da una explicación corta en español llano (ej. "puse 90 BPM porque es el rango típico del hip-hop").
- **`SHOULD` HU-C2.** Como aprendiz, quiero pedirle al co-piloto que me proponga el siguiente paso, para tener sensación de progreso.
  - *Criterio:* ante "¿y ahora qué?", el co-piloto sugiere un micro-paso concreto basado en el estado actual de la sesión.

**Épica D — Co-edición en tiempo real**
- **`MUST` HU-D1.** Como aprendiz, quiero modificar manualmente lo que el AI hizo (mover una nota, cambiar un parámetro) y que el co-piloto lo detecte al releer, para que sea co-producción de verdad.
  - *Criterio:* muevo una nota en el piano roll; cuando le pregunto, el co-piloto lee el estado actualizado y comenta el cambio.

**`COULD` (este sprint no):** voz (TTS/STT), detección de "frustración", export de progreso, sugerencias proactivas sin que el usuario pregunte.
**`WON'T` (este sprint):** UI propia, generación autónoma sin instrucción, multiusuario.

### 2.2 Requisitos no funcionales (NFR)

| ID | Requisito | Por qué |
|----|-----------|---------|
| NFR-1 | **Acción directa sin gate de confirmación.** El co-piloto ejecuta el comando inmediatamente; Ctrl+Z es el undo. | La fluidez de la co-producción es el valor core; un gate por acción rompería el flujo. |
| NFR-2 | **Narración obligatoria.** Toda acción de escritura va acompañada de una explicación en lenguaje llano. | La capa pedagógica vive en la narración, no en restringir acciones. |
| NFR-3 | **Local-first / privacidad.** Corre local; no sube la sesión a la nube salvo el mínimo de estado necesario para razonar. | Confianza, simplicidad, costo. |
| NFR-4 | **Lenguaje llano en español, sin jerga.** | El usuario es principiante total en música. |
| NFR-5 | **Costo de infraestructura ≈ 0** en Sprint 0. | Proyecto personal; corre en Claude Desktop / CLI + local. |
| NFR-6 | **Latencia conversacional ≤ 3 s** entre comando y acción visible. | Si tarda, se rompe la sensación de co-producir en vivo. |

> **Limitación conocida (Ctrl+Z):** una acción compuesta del AI (ej. crear un beat = varias sub-acciones) puede requerir varios Ctrl+Z separados, y algunas acciones disparadas por Max for Live pueden no aparecer en el undo stack de Ableton. Tenerlo en cuenta en la UX del co-piloto.

---

## 3. Arquitectura técnica

### 3.1 Decisión central
**Reusar el bridge, construir solo el cerebro de co-producción.** El trabajo de ingeniería de Sprint 0 NO es controlar Ableton; es el orquestador que decide qué hacer musicalmente y cómo narrarlo.

### 3.2 Componentes

```mermaid
graph TB
    A["Aprendiz<br/>(lenguaje natural)"] --> B["Shell del Co-piloto<br/>(Sprint 0: Claude Desktop / Claude Code CLI)"]
    B --> C["Orquestador de Co-producción<br/>(modelo + system prompt + criterio musical)"]
    C --> D["MCP Ableton<br/>(jpoindexter/ableton-mcp, Python, stdio)"]
    D --> E["Max for Live device<br/>(AbletonMCP.amxd, TCP localhost:9877)"]
    E --> F["Ableton Live 12 Suite (LOM)"]
    F -. "el usuario también edita aquí" .-> A
    D -. "lee estado" .-> C
    C -. "ejecuta acciones (sin gate)" .-> D
```

### 3.3 Decisiones de stack (con su razón)

- **Bridge / MCP:** **`jpoindexter/ableton-mcp`** (200+ tools read+write), transporte **stdio**. Usa un **Max for Live device** como puente al Live Object Model, lo cual requiere Ableton **Suite** (lo tienes). Es local — no pelees contra la corriente.
- **Por qué jpoindexter y no ahujasid/uisato:** `ahujasid` tiene 16 tools y `uisato` ~30; insuficientes para co-producción real. `jpoindexter` cubre crear pistas, cargar instrumentos, dibujar notas, mezclar y transportar — el set necesario para que el AI actúe de verdad.
- **Aislamiento de Python:** **`.venv` con Python 3.12** para el MCP server. Ojo: el código que corre *dentro* de Ableton usa el intérprete embebido de Ableton (stdlib limitada) — son runtimes distintos, no importar libs externas ahí.
- **Modo de acción:** **directo sin confirmación** (NFR-1). El AI ejecuta al recibir el comando.
- **Capa pedagógica (post-spike):** vive en el **system prompt** dentro de Claude Desktop. Tools propias a agregar encima de jpoindexter: `describe_state_for_beginner`, `explain_last_action`, `suggest_next_step`.
- **Currículo:** archivos **Markdown versionados en Git** (fáciles de iterar). Una lección = secuencia de micro-pasos que el co-piloto puede ejecutar y narrar.
- **Front-end:** **diferido**. v2 será una web app (React) al lado de Ableton, conectada via la REST API del MCP server (*pendiente validar que existe*).

### 3.4 El insight lean del MVP
Tú **ya corres Claude Desktop + MCP en Windows**. Entonces el MVP de Sprint 0 es: *`jpoindexter/ableton-mcp` instalado + un system prompt de co-piloto narrador + la lección "Mi primer beat"*, todo dentro de Claude Desktop. Cero front-end, cero servicio nuevo. Eso prueba la hipótesis central (¿funciona el bucle de co-producción narrada?) antes de invertir en código de producto.

---

## 4. Plan de Sprint 0 (1–2 semanas)

**Objetivo del sprint:** demostrar el bucle de co-producción funcionando: **lenguaje natural → acción en el DAW → cambio visible → AI lee el cambio → narra**.

**Spike de riesgo (haz esto PRIMERO, máx. 2-3 días):**
1. Instala `jpoindexter/ableton-mcp` (`.venv`, `pip install -e .`, `uv`) y el Max for Live device en Ableton.
2. Conéctalo a Claude Desktop (Windows Store) con `uvx ableton-mcp`.
3. Prueba el loop completo en una sesión real: lee estado, crea pista, beat compuesto, co-edición. Mide la latencia.
4. **Decisión go/no-go:** si los tests 1-3 pasan → sigues; si jpoindexter falla en 3 días → evalúa `hidingwill/AbletonBridge`.

> Detalle día a día, comandos exactos y errores conocidos en [task_plan.md](task_plan.md). Criterios de los 6 tests en el [design doc, §6](docs/superpowers/specs/2026-06-11-cadencia-sprint0-design.md).

**Backlog del sprint (tras el spike):**
- [ ] Escribir el system prompt del co-piloto (criterio musical + narración en lenguaje llano + acción directa) — cubre HU-C1, NFR-2, NFR-4.
- [ ] Redactar la lección "Mi primer beat" en Markdown (micro-pasos que el AI ejecuta y narra) — cubre HU-C2.
- [ ] Agregar las tools pedagógicas (`describe_state_for_beginner`, `explain_last_action`, `suggest_next_step`) — cubre HU-A1, HU-C1.
- [ ] Probar el bucle completo con 1 persona real que no sepa nada de Ableton — valida la North Star.

**Definición de "Hecho" del Sprint 0:** una persona sin experiencia co-produce "Mi primer beat" en una sesión dictándole al co-piloto, entendiendo qué pasó en cada paso, y tú tienes notas de qué falló.

---

## 5. Hacia dónde sigue (no es de este sprint, pero ancla la visión)
v2: tools pedagógicas maduras → currículo de varias lecciones → front-end React que vive al lado de Ableton (via REST API del MCP server, *pendiente validar*). Cada incremento es vertical y demostrable. WIP límite = 1: el spike es lo único "en progreso".
