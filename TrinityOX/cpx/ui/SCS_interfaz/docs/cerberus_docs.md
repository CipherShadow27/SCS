# Cerberus — El Guardián de las Sombras

En la cultura griega, Cerbero guardaba la puerta del inframundo: nadie entraba ni salía sin pasar por sus tres cabezas. En BigShadow Labs, Cerberus es la fortaleza de acceso de SCS: el perímetro que protege las sombras del sistema antes de llegar a Génesis.

## Las tres cabezas
1. **Identidad** — operador validado contra auth_manager/roles_db. Sin usuario real, no hay paso.
2. **Clave** — contraseña con bloqueo por intentos y cuarentena tras fallos repetidos.
3. **Token 2FA** — código TOTP opcional enrolado por usuario; la semilla nunca se muestra en pantalla.

## Piezas
- `ui/cp_login_frame.py` — Cerberus Perimeter: marco táctico, terminal Trinity, TrinityOX con pulsos por IA.
- `ui/widgets/entradas/cerberus_gate_scs.py` — tarjeta central de validación, QR y protocolo FIXER.
- `core/ia/cpx_kernel_scs.py` — núcleo CypherX: delega identidad/clave, suma TOTP, cuarentena y telemetría XentinelX.
- `ui/widgets/carga/cv_loading_frame.py` — Cerberus Veil: el velo que oculta los procesos de carga.

## Reglas
- CypherX defiende el perímetro en rojo fijo, aunque otra IA guarde el turno.
- La guardia por turno (PNX/XNX/CPX) cambia marco, anillo y pulso activo.
- Pulsos: PNX espectro de voz, XNX óptica/iris, CPX matriz sináptica.
- Recuperación solo por protocolo FIXER con código de un uso.
