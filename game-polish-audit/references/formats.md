# Report formats

The templates below are in Spanish; write the report in the user's language and translate their headings and labels if it is another one. Leave out any section that would be empty, except coverage. Write for a developer who will act on it: plain words, short sentences, one idea per sentence.

## Contents
1. General and follow-up report
2. Design question
3. Plan review
4. The register

---

## 1. General and follow-up report

```markdown
# Auditoría de pulido: <juego>
<fecha> · <modo> · <motor y versión> · <commit y rama>

## Lo principal
<Dos o tres frases: en qué estado está y qué cambiaría más la experiencia.>
<Si no se ha visto el juego en pantalla, se dice aquí.>

## Qué es el juego y qué proteger
<Fantasía, pilares, bucle y verbos en 3-5 líneas; lo deducido, marcado.>
<2-4 cosas concretas que ya funcionan y no conviene tocar, con su referencia.>

## Hallazgos principales
### P-012 · <Qué hacer, en imperativo>  (impacto alto · esfuerzo S · [WATCHED])
**Qué pasa:** <lo observado, con archivo y línea o captura>
**Por qué importa:** <qué siente o se pierde el jugador>
**Cómo arreglarlo:** <pasos concretos en este proyecto, con valores de partida para afinar>
**Cómo comprobarlo:** <qué ver, oír o medir>
<**Cuidado con:** solo si hay un riesgo real>

## El resto
| ID | Qué | Evidencia | Impacto | Esfuerzo | Arreglo |
|---|---|---|---|---|---|

## Fallos de programación encontrados de paso
| Dónde | Qué nota el jugador | Causa |
|---|---|---|

## Pruebas que solo puede hacer una persona
- [ ] <dónde, qué hacer y qué fijarse; una línea>

## Lo que no recomiendo
- <idea y motivo>

## Seguimiento            (solo si había auditoría anterior)
| ID | Hallazgo | Estado | Cómo se ha comprobado |
|---|---|---|---|

## Cobertura
| Parte | Vista en pantalla | Código leído | Sin revisar |
|---|---|---|---|
<Una fila por parte o familia. Si de una familia solo se ha visto una parte, cuáles faltan.>
Hallazgos descartados al comprobarlos: <n>. <Los que el usuario podría echar en falta, con el motivo.>
```

Up to five findings in "Hallazgos principales". In "El resto", one line each and a fix that can be acted on.

In "Seguimiento", list only what was open or changed status; the register has the full history.

## 2. Design question

```markdown
# <La pregunta>
<fecha> · <juego> · <commit>

## Respuesta corta
<La recomendación y el motivo, en 2-4 frases.>

## Cómo es hoy
<Lo que hace el juego, comprobado en código y pantalla.>

## Opciones
| Opción | Qué cambia para el jugador | Qué cuesta aquí | Riesgo |
|---|---|---|---|

## Lo que haría
<Pasos en orden, el primero lo bastante pequeño para probar la idea. Valores de partida.>

## Cómo saber si funciona
<Prueba concreta y qué resultado haría abandonar la idea.>

## Qué no he podido comprobar
```

Two to four options that differ for real, including "leave it as it is" when that is reasonable. Check the register first: a discarded idea is not an option.

## 3. Plan review

```markdown
# Revisión del plan: <plan>
<fecha> · <documento y versión> · <commit>

## Veredicto
<¿Se puede empezar? Qué hay que cambiar antes, en 2-4 frases.>

## Cambiar antes de empezar
### P-0xx · <qué>  (dónde está en el plan)
**Problema:** <qué choca: con el código, con otra parte del plan o con lo que vivirá el jugador>
**Cambio propuesto:** <texto o regla que pondría en su lugar>

## Decidir por el camino
| ID | Qué | Cuándo hay que saberlo |
|---|---|---|

## Lo que el plan da por hecho
| Supuesto | ¿Es cierto en el código? | Referencia |
|---|---|---|

## Bien resuelto
```

The assumptions table is the heart of it: go through every system, function and rule the plan relies on and check that it exists and does what the plan says. Then walk the plan as a player, from the first minute to the end, looking for repetition, sudden jumps, dead ends and rewards that arrive late.

## 4. The register

`REGISTRO.md` in the audit folder: one row per finding, for ever. It is what lets the next audit know what is already decided.

```markdown
# Registro de hallazgos
Una fila por hallazgo. Los números no se reutilizan.

| ID | Hallazgo | Origen | Estado | Decisión o comprobación |
|---|---|---|---|---|
| P-001 | <hallazgo en una línea> | <fecha del informe y número> | hecho | `<archivo>:<línea>`, visto el <fecha> |
```

- **Estado:** `abierto`, `parcial`, `hecho`, `aplazado` or `descartado`.
- `aplazado` and `descartado` are decisions of the user, with the reason if known. You may recommend dropping something, but its status stays `abierto` until they say so.
- Earlier reports with their own numbering ("paso 12") are imported once, in order, with that number under "Origen". Statuses written in those reports are claims to check, not facts.
- Ideas the user discarded elsewhere (documents, memory) also get a row, so that nobody proposes them again.
- Update rows, never delete them.
