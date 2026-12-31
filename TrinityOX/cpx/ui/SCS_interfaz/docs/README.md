# Documentación de SCS_App

Índice de la documentación viva del proyecto. Cada documento describe el
estado **validado** del sistema, no planes sin probar.

| Documento | Para qué sirve |
|---|---|
| `architecture.md` | Cómo está construida la app: ventana única, pantallas y flujo |
| `scripts_trinityox.md` | Convenciones `scs_*` y catálogo de scripts por IA |
| `sensor_onion_red.md` | Sensor .onion de XentinelX, regla de CypherX y panel RED |
| `asistente_personalidad.md` | Asistente no invasivo, personalidades y sonidos |
| `seguridad_secretos.md` | Secretos, privilegios, laboratorio y reglas Tor |
| `changelog.md` | Qué cambió, cuándo y en qué commit |
| `devlog.md` | Diario de trabajo: decisiones y validaciones por fecha |
| `privacidad.md` | Política de privacidad, leída desde DOSSIER |
| `terminos.md` | Términos y condiciones, leídos desde DOSSIER |
| `roadmap.md` | Lo que falta hacia la beta, en orden de trabajo |
| `diagramas_flujo.md` | Diagramas de flujo y casos de uso de SCS_App. |

## Regla de actualización

Cada día que el proyecto avanza, el mismo commit actualiza:

1. `changelog.md` — el cambio validado y su commit.
2. `devlog.md` — la decisión tomada y cómo se validó.
3. `roadmap.md` — se tacha lo cerrado y se reordena lo que sigue.

Si un documento y el código no coinciden, manda el código validado y el
documento se corrige ese mismo día.

> Actualización 2026-12-18: el roadmap beta quedó cerrado en 8 fases por
> dependencias, tras lluvia de ideas y análisis de viabilidad. Lo
> validado ese día (prompts, sonidos y sensor a tarjeta) ya está
> reflejado en `changelog.md`, `devlog.md` y los documentos de cada
> pieza. Lo que entra a la beta y lo que espera está en `roadmap.md`.

<!-- cierre-docs-2026-12-20 -->
> Actualización 2026-12-20: alfa cerrado con **KERNEL** (NÚCLEO,
> RED_NEURAL, UTIL_DECK, HARDWARE, DOSSIER), prompts modulares con editor
> interno, visor interno de documentos, registro estructurado por
> categoría, ticker sin IP pública y Salir con confirmación y limpieza de
> procesos hijos propios, todo validado por el operador. Siguiente paso:
> Fase 1 del roadmap, salud de la manada y SMART. Documentos legales en
> `privacidad.md` y `terminos.md`, leídos desde DOSSIER.

<!-- beta-interfaz-completa-2026-12-20 -->
> Actualización 2026-12-20: **beta 0.1.0-beta**, interfaz completa y
> validada. Siguiente paso: base de datos de roles; scripts nuevos
> después, con permisos por rol desde su nacimiento.
- [Interfaz de las IA](interfaz_ia.md) — pantallas PNX/XNX/CPX, plan guiado y chat adaptativo.
- [Fase 1 — PrimeNodeX](fase1_pnx.md) — contrato de scripts, sensores PNX, Plan Guiado y tarjeta de plan pendiente.
