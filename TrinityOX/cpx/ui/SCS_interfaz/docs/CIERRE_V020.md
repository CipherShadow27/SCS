# Cierre v0.2.0 — Genesis Citadel

## Flujo
main.py → core/app.py → cp_login_frame (Cerberus Perimeter) → cv_loading_frame (Cerberus Veil, precarga dashboard, mínimo 3 s) → tnxc_dashboard_frame (Genesis Citadel) → PNX/XNX/CPX/KERNEL con transición Cerberus ligera (cvt_overlay, fade suave).

## Cerberus
- Gate conectado a auth_manager/roles_db, TOTP solo con semilla en .env, cuarentena, FIXER, QR sin semilla visible.
- Terminal Trinity con color por IA, LEDs marco/HUD, sonidos login_ok/error/salir.
- Warm-up en login: imágenes y módulos precargados mientras se escribe la clave.
- Velo pinta primero, dashboard se construye detrás; cambio instantáneo al conceder acceso.

## Génesis
- Guardia real por turno (scs_guardia), repintado en vivo, pulso solo en guardia, main_/bnr_/wolf_ por rol.
- Tarjeta tips/frases de la guardia junto a gráfica, sin botón; botón de análisis y chat en tarjeta emergente de guardia.
- tactical_toast: pila por prioridad CPX>XNX>PNX, cupo 2 por agente, máximo 4, contador de repeticiones.
- Red real: CPU/RAM/Rx/Tx/interfaz, superficie Tor/VPN con sonido y tarjeta, sensor .onion a tarjeta CPX.
- Modal de salida, log en logs/, inactividad 300 s silenciosa, salida manual con sonido.

## Pendiente v0.2.0+
- Unificar tarjetas viejas de IA (Plan Guiado, asistente) a tactical_toast.
- Botones Génesis con función completa, chat flotante real, tips rotando.
- Pulido IA por piezas: PNX primero, luego XNX, CPX, KERNEL.
- Contrato IA futuro: RespuestaAgente (solo PNX plan, XNX strikes, delegación).
