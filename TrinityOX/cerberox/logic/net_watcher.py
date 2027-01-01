"""
============================================================
BIGSHADOW LABS | CerberOX
------------------------------------------------------------
Module:  CerberOX Engine
Version: 0.1.0-beta
------------------------------------------------------------
@Author:  CypherWolf
@Module:   net.watcher.py
@Description:Nodo de monitoreo de red desacoplado para detectar 
transiciones VPN, TOR y DESCONEXION.
============================================================
"""

import os
import socket
import threading
import time
from typing import Callable

class NetworkWatcher:
    """
    Monitor de red para laboratorio:
    - Servicio Tor base (9050) = Red normal (REPOSO).
    - VPN sobre red normal = VPN (Amarillo).
    - Tor Browser (9150) = TOR (Rojo).
    - VPN + Tor Browser = TOR/VPN.
    - Caída de demonio Tor (9050) = ALERTA crítica.
    """

    def __init__(self, on_transition: Callable[[str, str], None], interval: float = 2.0):
        self.on_transition = on_transition
        self.interval = interval
        self._running = False
        self._last_profile = self.detect_profile()
        # Confirmación en 2 ciclos solo para bajar a NORMAL_BASE o
        # CRITICAL_EXPOSED: una sonda 9150 que tarda no debe parpadear
        # TOR -> DESCONEXION -> TOR. Subir de canal sigue inmediato.
        self._candidato = None
        self._candidato_veces = 0

    def _is_port_open(self, port: int) -> bool:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.25):
                return True
        except OSError:
            return False

    def detect_profile(self) -> str:
        net_ifs = os.listdir("/sys/class/net/") if os.path.exists("/sys/class/net/") else []
        vpn_active = any(
            iface.startswith(("tun", "tap", "wg", "proton", "nordlynx"))
            for iface in net_ifs
        )

        tor_base_ok = self._is_port_open(9050)     # Demonio Tor base = red normal
        tor_browser_on = self._is_port_open(9150)  # Tor Browser = sesión Tor explícita

        # Si se cae el demonio Tor base (9050), es alerta crítica
        if not tor_base_ok and not vpn_active:
            return "CRITICAL_EXPOSED"

        if vpn_active and tor_browser_on:
            return "TOR/VPN"
        if vpn_active:
            return "VPN"
        if tor_browser_on:
            return "TOR"
        return "NORMAL_BASE"

    def start(self):
        if self._running:
            return
        self._running = True
        self._last_profile = self.detect_profile()
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        self._running = False

    def _loop(self):
        while self._running:
            time.sleep(self.interval)
            try:
                current = self.detect_profile()
                if current == self._last_profile:
                    self._candidato = None
                    self._candidato_veces = 0
                elif current in ("NORMAL_BASE", "CRITICAL_EXPOSED"):
                    if current == self._candidato:
                        self._candidato_veces += 1
                    else:
                        self._candidato = current
                        self._candidato_veces = 1
                    if self._candidato_veces < 2:
                        continue
                    self._candidato = None
                    self._candidato_veces = 0
                if current != self._last_profile:
                    prev = self._last_profile
                    self._last_profile = current

                    # 1. Caída del demonio Tor base (9050) -> ALERTA CRÍTICA
                    if current == "CRITICAL_EXPOSED":
                        self.on_transition("ALERTA", "#ff1744")
                    # 2. Conectas VPN sobre tu red normal -> VPN (Amarillo)
                    elif current == "VPN":
                        self.on_transition("VPN", "#ffee00")
                    # 3. Abres Tor Browser (9150) -> TOR (Rojo)
                    elif current == "TOR":
                        self.on_transition("TOR", "#ff2a2a")
                    # 4. Combinas VPN + Tor Browser -> TOR/VPN
                    elif current == "TOR/VPN":
                        self.on_transition("TOR/VPN", "#ff9e00")
                    # 5. Cierras VPN o Tor Browser y vuelves a tu red normal -> DESCONEXION
                    elif current == "NORMAL_BASE" and prev in ("VPN", "TOR", "TOR/VPN", "CRITICAL_EXPOSED"):
                        self.on_transition("DESCONEXION", "#00e5ff")
            except Exception:
                pass
