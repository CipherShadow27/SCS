# Scripts de TrinityOX

Cada IA ejecuta sus propios scripts dentro de la terminal embebida de su
módulo. Este documento fija las convenciones y el catálogo validado.

## Convenciones

- Nombres: generales `scs_<action>.sh`; de IA `scs_<ia>_<action>.sh`, minúsculas e inglés.
- Ubicación: `TrinityOX/pnx/`, `TrinityOX/xnx/`, `TrinityOX/cpx/` y
  `TrinityOX/util_deck/` para Herramientas. Las librerías compartidas viven en
  `core/lib/` (`scs_lib.sh`), porque son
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

### XentinelX — `TrinityOX/xnx/` (`neural_net/`, `sentinel_watch/`, `transmit_deck/`, `neural_override/`, `neural_lib/`)

| Script | Qué hace |
|---|---|
| `neural_net/scs_xnx_check_cpu.sh` | Estado y carga de CPU |
| `neural_net/scs_xnx_check_ram.sh` | Memoria RAM y presión de uso |
| `neural_net/scs_xnx_check_intrusions.sh` | Conexiones y vecinos de red (`ss`, `ip neigh`); sin modo promiscuo ni sniffers |
| `sentinel_watch/scs_xnx_onion_sensor.py` | Sensor .onion (ver `sensor_onion_red.md`) |

Inicializar ejecuta CPU → RAM → intrusiones en orden; cada uno también tiene
su botón individual.

### CypherX — `TrinityOX/cpx/`

Un solo script, `scs_cpx_guard.sh`, con modos:

- **Solo lectura, sin root:** `status` (sin argumento) y `analyze`.
- **Acciones con root:** `lockdown`, `patch`, `blackout`,
  `maltego`, `ghost`, `hunt`, `mask`, `stand_down` (alias previos aceptados). Solo como
  subcomando, con root y `--confirmar`, tras panel de confirmación en
  ventana y diálogo Polkit. Cancelar en Polkit devuelve `126`; no autorizado,
  `127`. Nunca desconecta la red ni cambia la MAC de forma automática.

La ejecución root es reutilizable desde `core/ejecutar_root.py`
(`comando_pkexec`): SCS nunca ve ni guarda la contraseña.

### PrimeNodeX — `TrinityOX/pnx/`

`scs_pnx_analyze_system.sh`: análisis completo y de solo lectura
del equipo — sistema, nodo, uptime, CPU, RAM, discos y particiones,
actualizaciones pendientes y servicios fallidos — cerrando con un plan
numerado. Modos `disks`, `updates` y `services`; Inicializar corre
el análisis completo.

### UTIL_DECK — `TrinityOX/util_deck/`

Utilidades con tarjeta propia, campo de texto cuando aplica y botón
Ejecutar: conversores (`scs_text2bin.sh`, `scs_hex2ansi.sh`), revisión de
legado (`scs_legacy_check.sh`), auditoría de comprimidos y duplicados (solo
informe, nunca borra ni mueve sin decisión del usuario), forja de USB
arrancable (`scs_usb_forge.sh`, doble confirmación, rechaza
particiones sueltas, discos no removibles y el disco del sistema) y
transferencia local temporal (`scs_siphon.sh`, start/stop/status con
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

<!-- NOMENCLATURA-SCRIPTS-2026-12-20 -->
## Nomenclatura y estructura (2026-12-20)

- Generales y UTIL_DECK: `scs_<action>.sh` en `TrinityOX/util_deck/`.
- De IA: `scs_<ia>_<action>.sh` en `TrinityOX/{pnx,xnx,cpx}/`
  (sensor: `sentinel_watch/scs_xnx_onion_sensor.py`).
- Laboratorio: `TrinityOX/lab/`, solo admin; ninguna herramienta de
  laboratorio se distribuye en el repositorio público. Los nombres
  `scs_lab_ddns_update.sh` (BEACON), `scs_lab_shadowgate.sh`
  (SHADOWGATE), `scs_cpx_port_scan.sh` (PROBE) y
  `scs_cpx_lockdown.sh` son catálogo reservado y muestran NO VALIDADO
  mientras el archivo no exista localmente. `scs_cpx_lockdown.sh`
  puede duplicar la contención de PHD: no crear sin decisión expresa.
- Cuarentena: `TrinityOX/quarantine/` guarda huérfanos, duplicados y
  stubs retirados de la UI, documentados en su README. No se ejecutan
  desde SCS y no se borran sin revisión.
- Librerías: los scripts resuelven `core/lib/scs_lib.sh` relativo a su
  propia ubicación; ninguna ruta absoluta de una máquina concreta.
- Codenames internos (la función real siempre está en esta doc y en la
  cabecera del script): TOASTER = análisis de sistema PNX,
  SENTINEL SWEEP = revisión de intrusiones XNX, DEEPWATCH = sensor
  .onion XNX, PHD = guardián CPX, FORGE = USB booteable,
  SIPHONING = transferencia local HTTP temporal.
- Modos CPX: `status`/`analyze` (lectura) y, con root + `--confirmar`,
  `lockdown`, `patch`, `blackout`, `maltego`, `ghost`, `hunt`, `mask`,
  `stand_down`. Los nombres anteriores se conservan como alias.
- Modos PNX: `status`, `disks`, `updates`, `services` (alias previos).
- SIPHONING: `start`, `stop`, `status` (alias previos).
  FORGE: `list`, `write` (alias previos).

## TRINITY-SCRIPTS-V1
PNX presencia discreta y tarjeta dinamica; SMART sin smartmontools = NO VALIDADO con plan, sin alerta.
XNX SURFACE/DNSWATCH/USBWARD; CPX KEYHOLDER/BEACONWATCH/AEGIS/ROOTWATCH/PURGEWATCH/SCOPEWARD.
Laboratorio GHOST: COMMANDWARD/MINDWARD/LINKWARD/PAYLOADWARD/SURFACE LAB.
Root solo FIXER; laboratorio GHOST/FIXER; VIGIA no ejecuta. Resumen PNX local, sin prompt crudo.

## IA-COLECTIVA-V2
Sensores XNX/CPX -> bus core/pnx_bridge.py evidencia redactada -> PNX plan/checklist.
Catalogo visible por IA con descripcion corta; Pedir Plan a PrimeNodeX tras hallazgo.
Briefing Genesis 3 lineas, chat defecto PNX, sidebar contigo, guardia intacta.
Comandos /engaño /salud /plan /estado /malware /ayuda delegando; root nunca por chat.
/engaño guarda contenido redactado local 600. Fondo diario opt-in un trabajo a la vez.
