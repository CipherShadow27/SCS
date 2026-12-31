# Fase 1 — PrimeNodeX [PNX]

Actualizado: 2026-12-22. Estado: **cerrada**, pendiente solo el checkpoint
de repositorio y respaldo del operador.

PrimeNodeX es la lógica, el líder y el contacto directo de TrinityOX. En
esta fase quedó completo trabajando solo con evidencia propia: revisa el
equipo, convierte lo encontrado en un Plan Guiado paso a paso y acompaña el
seguimiento en su Deck. Todavía no hereda alertas de XentinelX ni CypherX;
esa comunicación entre IA pertenece a fases posteriores.

## Contrato común de scripts

Todo script integrado habla el mismo idioma, en bash y en Python
(`scs_lib.sh` + `scs_lib.py`):

- Identidad declarada: IA propietaria y `action_id` estable.
- Resultado estructurado `scs.result/1`: estado, código, severidad, resumen
  humano, evidencia redactada, siguiente paso y duración.
- Tabla única de estados y salidas:

  | Estado | Salida | Significado |
  |---|---:|---|
  | en orden | 0 | Revisión completa, sin hallazgos |
  | error | 1 | Fallo real de ejecución |
  | hallazgo | 10 | Algo requiere atención; entra al plan |
  | no validado | 20 | No se pudo comprobar; nunca se presenta como sano |
  | no instalado | 21 | Falta una dependencia |
  | sin permiso | 22 | La dependencia o el dato existe, pero no se deja leer |
  | entrada inválida | 23 | Entrada no declarada o no válida; no se ejecuta |
  | tiempo agotado | 24 | La revisión se detuvo por límite de tiempo |
  | cancelado | 25 | El operador canceló |

- Dependencias por ruta real, incluido `/usr/sbin`: **NO INSTALADO**,
  **SIN PERMISO** y **NO VALIDADO** nunca se confunden.
- Evidencia redactada antes de emitirse: IP, MAC, rutas del hogar,
  credenciales y seriales no viajan al plan ni al chat.
- Root solo se verifica; la librería jamás invoca `sudo`/`pkexec`. La
  elevación, cuando aplica, la pide la interfaz una sola vez por acción y
  solo para el rol autorizado.
- Dentro de SCS el resultado viaja a un archivo interno. La terminal
  muestra el detalle legible; la lógica lee la evidencia estructurada,
  nunca el texto de la terminal.

## Piezas integradas, una por una

| Orden | Pieza | Superficie | Qué aporta |
|---|---|---|---|
| 1 | `boot_doctor` | Salud de la manada | Servicios de arranque lentos (≥10 s) y presión de `/boot` (≥85 %). Kernels instalados: dato informativo. Sin datos: no validado |
| 2 | `cyber_hygiene` | Salud de la manada | Actualizaciones desde la caché local de APT. uBlock/KeePass: recomendación opcional, no hallazgo |
| 3 | `analyze_system` | Inicializar BIO-CHASSIS | Resumen del chasis: sistema, encendido, CPU, RAM y servicios fallidos. No repite APT, discos, SMART ni arranque |
| 4 | `disk_health` | Salud de la manada / SMART completo | Espacio, errores de E/S y SMART. Salud sin root; SMART completo con una sola elevación para todos los discos |
| 5 | `plan_builder` | Plan Guiado | Consolida la evidencia de los cuatro sensores sin reejecutarlos, deduplica y ordena por riesgo |

Cada sensor corre una vez, por su IA propietaria. `plan_builder` es una
función pura sobre la evidencia ya emitida: repetir una revisión no duplica
pasos, y si una corrida nueva cierra en orden, el hallazgo anterior deja de
salir en el plan.

## Plan Guiado y seguimiento

- Cada hallazgo se convierte en un paso con **precaución de falso
  positivo**: verificar antes de tocar nada, nada se da por hecho.
- Botones por paso: **Automatizar** solo cuando hay una acción segura
  registrada, **Explicar en chat** y **Confirmar hecho**, que avanza al
  siguiente paso con acuse de PrimeNodeX en el Deck.
- Todos los pasos confirmados: PrimeNodeX cierra indicando que todo está
  en orden. Pendientes: aviso de precaución y **Retomar cuando yo decida**,
  sin repetir ni forzar.
- Confirmar hecho marca el paso; no borra la evidencia. Si se reanaliza y
  el hallazgo sigue presente, vuelve al plan.
- Lo no validado nunca se presenta como sano: el plan pide completar la
  validación, por ejemplo leer SMART con elevación cuando el operador
  decida.

## Presencia sin invadir

- El Plan Guiado lo firma PrimeNodeX y su Deck conserva el contexto del
  paso actual.
- Al llegar a Génesis, si el último plan tiene pasos sin confirmar,
  PrimeNodeX avisa **una sola vez** con una tarjeta: **Ver plan** entra a
  su zona y reanuda en el paso guardado sin ejecutar ningún script;
  **Preguntar** abre su chat con el aviso como contexto.
- Plan completo, plan limpio o sin plan: ninguna tarjeta. El silencio
  también es información.

## Cierre de la fase

La Fase 1 se validó pieza por pieza en el equipo del operador: contrato en
bash y Python, cada script en su superficie, plan sin duplicados al repetir
revisiones, acuse de Confirmar hecho con la terminal limpia y tarjeta de
plan pendiente reanudando en el paso correcto.

Queda únicamente el checkpoint de repositorio y respaldo (tar) a decisión
del operador. La Fase 2 (XentinelX) no forma parte de este cierre y
empezará, cuando se decida, con el mismo método: contratos primero, un
script por vez en su zona, validación y checkpoint antes del siguiente.
