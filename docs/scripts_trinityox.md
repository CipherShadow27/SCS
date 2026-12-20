# Scripts de TrinityOX

Cada IA ejecuta sus propios scripts dentro de la terminal embebida de su
módulo. Este documento fija las convenciones y el catálogo validado.

## Convenciones

- Nombres con prefijo `scs_`: `scs_<nombre>_<ia>.sh`.
- Ubicación: `TrinityOX/pnx/`, `TrinityOX/xnx/`, `TrinityOX/cpx/` y
  `TrinityOX/ext/` para Herramientas. Las librerías compartidas viven en
  `core/lib/` (`scs_lib.sh`, `scs_ui_engine.sh`, `scs_visual.sh`), porque son
  del núcleo y las usan todas las IAs.
- **Los mensajes emergentes son solo de la interfaz Python.** Un script bash
  escribe únicamente texto en la terminal embebida: sin `notify-send`, sin
  diálogos GUI, sin `clear`, sin `read`. La interfaz decide tarjeta, IA,
  riesgo y registro.
- Cierre estándar: línea `FIN: OK` o `FIN: ERROR` y código de salida
  `0` ok · `1` error · `2` falta confirmación · `3` sin privilegios.
- La variable `SCS_APP=1` distingue la ejecución dentro de SCS (salida plana
  para la terminal embebida, sin emojis) de la ejecución suelta en Debian
  (colores y visuales completos).
- Solo lectura por defecto. Lo que modifica el sistema exige root y
  `--confirmar`; sin confirmación, el script se detiene con código `2`.

## Catálogo validado

### XentinelX — `TrinityOX/xnx/`

| Script | Qué hace |
|---|---|
| `scs_check_cpu_xentinelx.sh` | Estado y carga de CPU |
| `scs_check_ram_xentinelx.sh` | Memoria RAM y presión de uso |
| `scs_check_intrusions_xentinelx.sh` | Conexiones y vecinos de red (`ss`, `ip neigh`); sin modo promiscuo ni sniffers |
| `scs_sensor_onion_xentinelx.py` | Sensor .onion (ver `sensor_onion_red.md`) |

Inicializar ejecuta CPU → RAM → intrusiones en orden; cada uno también tiene
su botón individual.

### CypherX — `TrinityOX/cpx/`

Un solo script, `scs_phd_cypherx.sh`, con modos:

- **Solo lectura, sin root:** `estado` (sin argumento) y `analisis`.
- **Acciones con root:** `contencion`, `actualizacion`, `antiscan`,
  `maltego`, `ghost`, `intrusos`, `mac`, `desactivar`. Solo como
  subcomando, con root y `--confirmar`, tras panel de confirmación en
  ventana y diálogo Polkit. Cancelar en Polkit devuelve `126`; no autorizado,
  `127`. Nunca desconecta la red ni cambia la MAC de forma automática.

La ejecución root es reutilizable desde `core/ejecutar_root.py`
(`comando_pkexec`): SCS nunca ve ni guarda la contraseña.

### PrimeNodeX — `TrinityOX/pnx/`

`scs_analizar_tostadora_primenodex.sh`: análisis completo y de solo lectura
del equipo — sistema, nodo, uptime, CPU, RAM, discos y particiones,
actualizaciones pendientes y servicios fallidos — cerrando con un plan
numerado. Modos `discos`, `actualizaciones` y `servicios`; Inicializar corre
el análisis completo.

### Herramientas — `TrinityOX/ext/`

Utilidades con tarjeta propia, campo de texto cuando aplica y botón
Ejecutar: conversores (`scs_text2bin.sh`, `scs_hex2ansi.sh`), revisión de
legado (`scs_legacy_check.sh`), auditoría de comprimidos y duplicados (solo
informe, nunca borra ni mueve sin decisión del usuario), forja de USB
arrancable (`scs_shadow_usb_forge.sh`, doble confirmación, rechaza
particiones sueltas, discos no removibles y el disco del sistema) y
transferencia local temporal (`scs_transfer.sh`, iniciar/detener/estado con
PID guardado; se enciende solo cuando se necesita).

Toda herramienta puede cancelarse desde la interfaz: el botón termina el
árbol de procesos completo sin dejar residuos.

## Scripts de la beta (decididos 2026-12-18, aún no validados)

Orden de entrada según `roadmap.md`. Nada de esto se da por hecho hasta
validarse en Debian real; se documenta aquí el alcance decidido.

1. **Salud de la manada y SMART (PrimeNodeX), primero.** Resumen al
   entrar a Génesis con plan numerado y lectura SMART de solo lectura;
   disco sin soporte se declara NO VALIDADO, nunca salud inventada.
2. **Lynis filtrado (PrimeNodeX)** y **chkrootkit por tiempos
   (XentinelX):** programados, cancelables, aviso solo si hay hallazgo;
   chkrootkit se presenta como «revisar», no como veredicto.
3. **ClamAV programado en horario muerto:** alcance limitado, prioridad
   baja, cuarentena nunca automática. Condición previa: resolver el
   servicio de actualización de firmas que viene fallando.

Regla común: por tiempos, nunca residentes; pausa si el equipo está en
uso; salida limpia con `FIN: OK`/`FIN: ERROR` como el resto del catálogo.

<!-- cierre-docs-2026-12-20 -->
## Actualización 2026-12-20 — Registro de scripts y UTIL_DECK [VALIDADO]

Las utilidades viven en **UTIL_DECK** dentro de KERNEL, con la terminal fija,
una salida limpia a la vez y cancelación segura ya validadas. El Laboratorio
solo aparece y se ejecuta con máximos permisos; sin ellos, vista informativa
de qué hace cada herramienta, nunca ejecución.

Cada script activado —desde UTIL_DECK, módulos o Génesis— queda en el
registro estructurado, categoría **scripts**: inicio, fin, error o
cancelación, con el usuario que lo activó y la vía (PNX/XNX/CPX o
utilidades), sin argumentos sensibles. Al confirmar Salir, los procesos
hijos propios en curso se cierran de forma verificada y el cierre queda
registrado; ningún proceso ajeno se toca.
