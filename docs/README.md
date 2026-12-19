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
