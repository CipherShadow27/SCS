import socket
import threading
import time
import traceback
from typing import Callable, Optional

import sys
from pathlib import Path

SUBSYSTEM_ROOT = Path(__file__).resolve().parent
if str(SUBSYSTEM_ROOT) not in sys.path:
    sys.path.insert(0, str(SUBSYSTEM_ROOT))
    
from TrinityOX.cerberox.brain.cerberus_arbiter import CerberusArbiter
from TrinityOX.cerberox.core.social_shield import CerberusSocialShield
from TrinityOX.cerberox.core.trinity_bus import TrinityBus

class CerberusGateway:
    """
    Firewall y Watchdog de arranque para integrar CerberOX dentro de SCS.
    - Ejecuta auditoría inicial sin congelar la interfaz.
    - Intercepta excepciones no controladas para evitar caídas de SCS.
    - Filtra comandos y mensajes antes de delegarlos a las IAs.
    """

    def __init__(self, hud_panel=None, fallback_card_fn: Optional[Callable] = None):
        self.hud = hud_panel
        self.fallback_card_fn = fallback_card_fn  # Función de tarjetas visuales de SCS si HUD cae

        self.bus = TrinityBus()
        self.arbiter = CerberusArbiter(bus=self.bus, callback_ui=self._on_arbiter_event)
        self.shield = CerberusSocialShield(canales_autorizados={"telegram", "correo", "cli_scs"})

        # Registro de estado de los 3 agentes (se irán activando al limpiarlos)
        self.estado_agentes = {
            "PrimeNodeX": "OFFLINE (Pendiente)",
            "XentinelX": "OFFLINE (Pendiente)",
            "CypherX": "OFFLINE (Pendiente)",
        }
        self._lock = threading.Semaphore(1)

    def registrar_agente(self, nombre: str, online: bool = True):
        """Permite a SCS reportar cuando PNX, XNX o CPX entran en línea."""
        self.estado_agentes[nombre] = "ONLINE" if online else "OFFLINE"
        self._notificar("CerberOX", f"Agente {nombre} -> {self.estado_agentes[nombre]}", nivel="INFO")

    def iniciar_auditoria_arranque(self):
        """Lanza el diagnóstico completo en segundo plano al abrir SCS."""
        threading.Thread(target=self._rutina_boot_audit, daemon=True).start()

    def _rutina_boot_audit(self):
        time.sleep(0.6)  # Espera breve a que termine de renderizar el dashboard de SCS
        self._cambiar_hud("ESCANEO", "#22C55E")
        self._notificar("CerberOX", "Iniciando auditoría de perímetro y módulos SCS...", nivel="INFO")

        problemas = []

        # 1. Verificar RAM disponible (umbral seguro: 450 MB)
        ram_mb = self._check_ram_mb()
        if ram_mb < 450:
            problemas.append(f"RAM baja ({ram_mb} MB libres)")

        # 2. Verificar demonio base Tor (puerto 9050)
        if not self._check_puerto(9050):
            problemas.append("Túnel base Tor (9050) fuera de línea")

        # 3. Verificar carpetas críticas locales de CerberOX
        base_dir = Path(__file__).resolve().parents[2]
        for sub in ("brain", "core", "logic", "logs"):
            if not (base_dir / sub).exists():
                problemas.append(f"Directorio faltante: {sub}/")

        # 4. Reportar estado de enlace de los 3 agentes
        activos = sum(1 for v in self.estado_agentes.values() if v == "ONLINE")
        self._notificar(
            "CerberOX",
            f"Telemetría: RAM {ram_mb}MB | Agentes en línea: {activos}/3",
            nivel="INFO",
        )

        time.sleep(1.2)
        if problemas:
            detalle = " | ".join(problemas)
            self._cambiar_hud("ALERTA", "#FF0022")
            self._notificar("ALERTA", f"BOOT AUDIT CON FALLOS: {detalle}", nivel="CRITICAL")
        else:
            self._notificar("CerberOX", "Perímetro íntegro. Firewall activo en guardia.", nivel="INFO")
            self._cambiar_hud("REPOSO", "#00F0FF")

    def inspeccionar_trafico(self, origen: str, contenido: str, canal: str = "cli_scs") -> dict:
        """Punto único de entrada: pasa cualquier instrucción o mensaje por el firewall."""
        # 1. Filtro anti-inyección / perímetro social
        res_shield = self.shield.inspeccionar_mensaje(
            canal=canal,
            remitente=origen,
            contenido=contenido,
            agentes_fn={},
        )
        if res_shield.get("estado") in ("bloqueo", "cuarentena"):
            modo = "ALERTA" if res_shield["estado"] == "bloqueo" else "CUARENTENA"
            col = "#FF0022" if modo == "ALERTA" else "#F97316"
            self._cambiar_hud(modo, col)
            self._notificar("ALERTA", f"[{origen}] {res_shield.get('motivo')}", nivel="CRITICAL")
            return {"autorizado": False, "motivo": res_shield.get("motivo")}

        return {"autorizado": True, "motivo": "Tráfico validado por CerberOX"}

    def instalar_escudo_excepciones(self):
        """Captura errores no manejados en SCS para que no cierren la app de golpe."""
        hook_anterior = sys.excepthook

        def manejar_error(exc_type, exc_value, exc_tb):
            resumen = f"{exc_type.__name__}: {exc_value}"
            self._cambiar_hud("GLITCH", "#FF0055")
            self._notificar("ALERTA", f"Excepción contenida en SCS -> {resumen}", nivel="CRITICAL")
            traceback.print_exception(exc_type, exc_value, exc_tb)
            if hook_anterior and hook_anterior is not sys.__excepthook__:
                hook_anterior(exc_type, exc_value, exc_tb)

        sys.excepthook = manejar_error

    # --- Helpers internos ---
    def _on_arbiter_event(self, evento: str, payload: dict):
        if evento == "CERBERUS_FRENO":
            self._cambiar_hud("ALERTA", "#FF0022")
            self._notificar("ALERTA", payload.get("motivo", "Freno activado"), nivel="CRITICAL")

    def _cambiar_hud(self, modo: str, color: str):
        if self._hud_vivo():
            if modo == "REPOSO":
                self.hud.after(0, self.hud.return_to_reposo)
            else:
                self.hud.after(0, lambda: self.hud.set_system_state(modo, color, source="FIREWALL"))

    def _notificar(self, tag: str, mensaje: str, nivel: str = "INFO"):
        if self._hud_vivo():
            self.hud.after(0, lambda: self.hud.terminal.insertar_inmediato(tag, mensaje))
        elif callable(self.fallback_card_fn):
            # Si CerberOX está caído, desvía a las tarjetas visuales de SCS (Modo Autómata)
            self.fallback_card_fn(titulo=f"SCS // {tag}", mensaje=mensaje, nivel=nivel)

    def _hud_vivo(self) -> bool:
        try:
            return (
                self.hud is not None
                and self.hud.winfo_exists()
                and getattr(self.hud.core, "running", False)
            )
        except Exception:
            return False

    @staticmethod
    def _check_ram_mb() -> int:
        try:
            with open("/proc/meminfo", "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("MemAvailable:"):
                        return int(line.split()[1]) // 1024
        except Exception:
            pass
        return 9999

    @staticmethod
    def _check_puerto(port: int) -> bool:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.3):
                return True
        except OSError:
            return False
