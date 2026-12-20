# TrinityOX/quarantine — Cuarentena de scripts

Scripts retirados de la interfaz el 2026-12-20 por huérfanos,
duplicados o stubs. No se ejecutan desde SCS, no se borran sin
revisión expresa y no deben revivir sin reescritura y validación.

| Archivo | Motivo |
|---|---|
| `util_deck/scs_LegacyCheck.sh` | Duplicado de `scs_legacy_check.sh` |
| `cpx/cpx_check.sh` | Huérfano; mostraba IP pública; superado por PHD |
| `cpx/cpx_shield.sh` | Stub; cargaba una librería inexistente |
| `cpx/cpx_ghost` | Huérfano sensible; ruta vieja ajena a SCS |
| `lib/common.sh`, `lib/security.sh` | Librerías viejas; vigente: `core/lib/scs_lib.sh` |
| `lib/core_security.sh` | Stub que fingía verificación; retirado de Cerberus |
| `lib/net_monitor.sh` | Solo cabecera, sin funciones |
