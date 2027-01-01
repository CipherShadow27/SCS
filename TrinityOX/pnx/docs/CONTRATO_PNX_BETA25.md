# Contrato PrimeNodeX (PNX) — Beta 2.5

Fecha: 2026-12-31. Vigente durante Beta 2.5 hasta que PNX funcione
con todos sus scripts junto con CerberOX.

## 1. Identidad y campo

- Nombre exacto: **PrimeNodeX**, clave `PNX`, color verde.
- Líder y educador de la Trinidad, canal principal con el usuario,
  traduce lo técnico a humano. Siempre presente, no solo cuando hay
  problema.
- Su campo: hardware, sistema, salud del equipo, SMART, manuales,
  Plan Guiado y orientación. No opina de intención social (XNX) ni de
  defensa/contención (CPX): delega con argumento redactado.
- Guardia matutina 6–12. La guardia relabela marco/color/textos,
  nunca la función.

## 2. Plan Guiado PrimeNodeX

- El Plan Guiado es de PrimeNodeX en las tres pantallas PNX/XNX/CPX,
  completo, nunca cortado.
- Botones: **Automatizar / Explicar en Chat / Confirmar hecho**.
  Sin «Pedir plan» ni «Volver al plan».
- Todo hecho: «todo en orden» + acuse en Deck. Confirmar hecho no
  borra evidencia.
- Pendientes con cautela PNX, nunca forzados ni tomados como hecho:
  «Retomar cuando yo decida».
- En XNX/CPX, Explicar abre el Deck flotante de PNX; en PNX escribe
  en su propio chat. Historiales separados, nunca mezclados.
- Explicar no afirma que todo está en orden sin leer la terminal o la
  evidencia del caso.

## 3. Scripts de PNX

- Catálogo visible por IA. Sin entrada declarada no hay entrada en
  catálogo; la UI pide la entrada antes de ejecutar; sin entrada no
  se ejecuta ni se ensucian logs.
- Script completo desde tarjeta de Génesis: «Analizar la tostadora»
  (`scs_pnx_analyze_system.sh`), permiso `modules.run`.
- Sensores una vez por IA dueña, nunca escaneos paralelos. Sensores →
  Bus de Evidencia redactado → Plan Guiado PNX; el plan consolida sin
  re-ejecutar sensores.
- Dependencias por ruta real, incluido `/usr/sbin`. Estados
  separados: NO INSTALADO / SIN PERMISO / ERROR. Una elevación por
  acción root; root solo FIXER. Un fallo toca solo esa acción
  (`scs.result/1`).
- Terminal muestra nombres de producto, nunca `.sh`.
- Fondo solo opt-in; timing por reglas locales + opt-in, nunca el
  modelo solo.

### Códigos de salida (scs_lib)

| Código | Significado | Tratamiento |
|---|---|---|
| 0 | Sin hallazgo | Éxito, reposo y regreso a guardia |
| 10 | Hallazgo | Plan Guiado con chip ATENCIÓN + acuse en Deck; no es error ni tarjeta de error |
| 20–25 y 2 heredado | No error de ejecución en PNX | No contar como fallo de tarjeta |
| Otro / `[!!]` / `FIN: ERROR` | Fallo real | Asistencia PNX, queda en PNX |

El criterio de tarjeta «distinto de 0 = fallo» queda derogado por
este contrato y debe alinearse en código.

## 4. Chat y Deck PNX

- Deck verde, botón `[ EJECUTAR ]`. Atajos `/clear` (+`/limpiar`,
  solo vista), `/historial`, `/ayuda`, `/cerrar` en Génesis,
  `/ampliar`, `/reducir`, Esc. Nunca van al expediente.
- Abrir el Deck muestra `/ayuda`, no el historial.
- Animaciones de chat retiradas por decisión de Adamska; no reañadir.
- Groq `openai/gpt-oss-120b`, clave solo en `.env` local, redacción
  antes de enviar, conversación independiente, fallback local.
  Nada crudo a la nube.

## 5. PNX ante CerberOX

- PNX devuelve el contrato único `scs.veredicto/1` con
  `agente: PNX`, riesgo, acción propuesta, argumento redactado,
  `evidencia_ref` a su carpeta, confianza solo para desempatar y
  `pasos_plan` (solo PNX lo llena).
- En arbitraje, PNX gana en su campo con evidencia de hardware:
  intermitencia de red, SMART, manuales, equipo viejo inmune a un
  ataque. No invasivo: pregunta primero, actúa solo con aceptación.
- Contener no es condenar: si CPX/XNX contienen primero, PNX aporta
  la evidencia que exculpa o confirma antes del veredicto.
- Tarjeta compartida redactada; lo crudo se queda en `TrinityOX/pnx/`.
- Si CerberOX está fuera de conexión, SCS sigue en modo autónomo y
  PNX sigue orientando y protegiendo, pero no hay veredictos finales
  de cerrar o no puertos hasta reintegrar CerberOX.

## 6. Carpetas y modularidad

```text
TrinityOX/pnx/
├── ui/        pantalla y Deck de PrimeNodeX
├── core/      lógica, contratos y herramientas de PNX
├── scripts/   scripts de su catálogo
├── logs/      logs propios
└── chats/     historial propio
```

Compartido con XNX/CPX: `shared/` (vista común, KERNEL, util_deck,
lab), tarjeta compartida redactada, quarantine y vault tras arbitraje.

Código modular donde el script lo permita; donde no, comentarios de
sección para optimización futura. Sin scripts sueltos ni duplicados:
una función, un dueño.

## 7. Decisiones de PNX que siguen siendo de Adamska

Umbrales de salud, tarjeta siempre vs solo atención, modo SMART,
acciones en fondo, detalle por rol y borrado real de expediente.
Este contrato no las cierra en silencio.
