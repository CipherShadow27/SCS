"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.2.5-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     tnxc_dashboard:frame.py
@Description: Dashboard Génesis completo con 
TacticalMonitorShell, dock colapsable y ticker.
============================================================
"""

from pathlib import Path
import re
import tkinter as tk
import customtkinter as ctk
from ui.widgets.dashboard.tactical_dock import CollapsibleTacticalDock
from ui.widgets.dashboard.ia_cards_grid import TrinityCardsGrid
from ui.widgets.dashboard.tactical_monitor_frame import TacticalMonitorShell
from ui.widgets.dashboard.nodal_salida import TacticalExitModal
from ui.widgets.ia.tactical_toast import TacticalToastManager
from ui.widgets.dashboard.accion_tarjeta import AccionTarjetas


class GenesisCitadelFrame(AccionTarjetas, ctk.CTkFrame):

    TURNOS = {
        "PrimeNodeX": {
            "key": "pnx",
            "color": "#00ff66",
            "titulo": "TURNO MATUTINO · PRIMENODEX AL MANDO",
            "frases": [
                "Aquí no ocultamos comandos; mira el código y entiende qué estás disparando.",
                "Un hacker de verdad no aprieta botones a ciegas: lee la salida y domina el sistema.",
                "Solo lectura primero. Romper el entorno propio es de novatos con prisa.",
            ],
        },
        "XentinelX": {
            "key": "xnx",
            "color": "#a855f7",
            "titulo": "TURNO VESPERTINO · XENTINELX VIGILANDO",
            "frases": [
                "Ese pico en tu CPU no parece inocente... ¿tenemos visita o me estás ocultando algo?",
                "La mente humana cae mucho más rápido que cualquier cifrado de 256 bits.",
                "Estoy vigilando cada hilo de ejecución; aquí nadie entra sin que yo lo note.",
            ],
        },
        "CypherX": {
            "key": "cpx",
            "color": "#ff2a2a",
            "titulo": "TURNO NOCTURNO · CYPHERX EN GUARDIA",
            "frases": [
                "Contención total. Nadie entra, nadie sale.",
                "Toda elevación de privilegios exige confirmación explícita. Sin excepciones.",
                "Perímetro sellado. Monitoreo de red y procesos en ejecución.",
            ],
        },
    }

    TIPS = [
        "El acceso root es un privilegio de emergencia, no una rutina de trabajo.",
        "Revisa tus puertos en escucha con ss -tulnp; cada puerto abierto es una invitación.",
        "Un enlace .onion activo sin tu autorización suele indicar tráfico encubierto o malware.",
        "El modo solo lectura evita desastres; eleva privilegios únicamente cuando sea indispensable.",
        "Audita tus tareas programadas (cron jobs); ahí es donde se oculta la persistencia.",
    ]

    def __init__(self, master, turno=None, on_exit=None, on_logout=None, show_frame_callback=None, **kwargs):
        super().__init__(master, fg_color="#050608", **kwargs)
        if not turno:
            try:
                from core.sistema.scs_guardia import guardia_actual
                turno = guardia_actual()["nombre"]
            except Exception:
                turno = "PrimeNodeX"
        if not turno:
            try:
                from core.sistema.scs_guardia import guardia_actual
                turno = guardia_actual()["nombre"]
            except Exception:
                turno = "PrimeNodeX"
        self._ia_turno = turno
        self._on_exit = on_logout or on_exit
        self._ticker_pos = 0
        self._ticker_texto = ""
        self._tip_idx = 0
        self._frase_idx = 0

        color_ini = self.TURNOS[turno]["color"]

        # 1. Marco exterior estilo monitor táctico con LEDs y reloj
        self.monitor = TacticalMonitorShell(
            self,
            color=color_ini,
            titulo="BSL_MONITOR // GENESIS",
        )
        self.monitor.pack(fill="both", expand=True)

        # 2. Dock lateral colapsable dentro de self.monitor.body
        self.dock = CollapsibleTacticalDock(
            self.monitor.body,
            turno=self._ia_turno,
            on_select=self._cambiar_pantalla,
            on_exit=self._pedir_salida,
        )
        self.dock.pack(side="left", fill="y", padx=(4, 8), pady=4)

        # 3. Área central principal dentro de self.monitor.body
        self.genesis_area = ctk.CTkFrame(
            self.monitor.body,
            fg_color="#080a0e",
            corner_radius=12,
            border_width=1,
            border_color="#171b24",
        )
        self.genesis_area.pack(side="left", fill="both", expand=True, padx=(0, 4), pady=4)

        # Cabecera táctica
        header = ctk.CTkFrame(self.genesis_area, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(10, 4))

        ctk.CTkLabel(
            header,
            text="TrinityOX",
            font=ctk.CTkFont(family="JetBrains Mono", size=20, weight="bold"),
            text_color="#f8fafc",
        ).pack()

        self.turno_lbl = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color=color_ini,
        )
        self.turno_lbl.pack(pady=(1, 0))


        # 4. Cuadrícula simétrica de las 3 tarjetas de IA
        self.cards_grid = TrinityCardsGrid(
            self.genesis_area,
            turno=self._ia_turno,
            on_action=self._accion_tarjeta_ia,
            on_open_module=self._cambiar_pantalla,
        )
        self.cards_grid.pack(fill="x", padx=12, pady=(4, 6))

        # 5. Barra inferior integrada (siempre visible abajo)
        self.footer_bar = ctk.CTkFrame(
            self.genesis_area,
            height=28,
            fg_color="#0c0f15",
            corner_radius=8,
            border_width=1,
            border_color="#1b212c",
        )
        # footer solo en pantallas IA/KERNEL, no en Genesis
        self.footer_bar.pack_propagate(False)

        self.footer_dot = ctk.CTkLabel(
            self.footer_bar,
            text="●",
            width=16,
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color=color_ini,
        )
        self.footer_dot.pack(side="left", padx=(10, 4))

        self.tip_btn = ctk.CTkButton(
            self.footer_bar,
            text="TIP >",
            width=52,
            height=20,
            corner_radius=5,
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            fg_color="#151a24",
            hover_color="#1f2736",
            text_color=color_ini,
            command=self._reconstruir_ticker,
        )
        self.tip_btn.pack(side="right", padx=(6, 8))

        self.footer_label = ctk.CTkLabel(
            self.footer_bar,
            text="",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color="#cbd5e1",
            anchor="w",
        )
        self.footer_label.pack(side="left", fill="x", expand=True)

        # Cerberus: terminal de avisos (izquierda) y ojo (derecha)
        from TrinityOX.cerberox.core.ui.widgets.hud_cerberox import CerberusPanel
        self.cerberus = CerberusPanel(self.genesis_area)
        self.cerberus.pack(fill="both", expand=True, padx=16, pady=(2, 4))

        self.toasts = TacticalToastManager(self.genesis_area, monitor_shell=self.monitor)
        self.winfo_toplevel().bind("<F3>", lambda e: [self.toasts.mostrar(agente="CypherX", titulo=t, mensaje=m) for t, m in [("TRÁFICO .ONION DETECTADO","Actividad Tor sin VPN."),("VPN CAÍDA","Túnel perdido."),("ESCANEO DE PUERTOS","Sondeo externo detectado.")]] or self.toasts.mostrar(agente="XentinelX", titulo="CONDUCTA EN RED", mensaje="Intención bajo observación."))
        self.winfo_toplevel().bind("<F2>", lambda e: self.toasts.mostrar(
            agente=self._ia_turno, titulo="ALERTA DE GUARDIA",
            mensaje="Prueba de tarjeta emergente.",
            btn_script_txt={"PrimeNodeX":"Analizar la tostadora","XentinelX":"Veamos qué secretos ocultas","CypherX":"Activar Protocolo BSL"}.get(self._ia_turno, "Ejecutar"),
            on_script=lambda: self._accion_tarjeta_ia(self.TURNOS[self._ia_turno]["key"]),
            btn_chat_txt="Abrir chat", on_chat=lambda: print("[CHAT] guardia")))
        if not turno:
            try:
                from core.sistema.scs_guardia import guardia_actual
                turno = guardia_actual()["nombre"]
            except Exception:
                turno = "PrimeNodeX"
        self.cambiar_turno(turno)
        self._vigilar_turno()
        self.after(6000, self._tarjeta_guardia)
        self._desplazar_footer()
        self._loop_metricas()

    def _tarjeta_guardia(self):
        cfg = self.TURNOS[self._ia_turno]
        self.toasts.mostrar(agente=self._ia_turno, titulo="GUARDIA EN TURNO",
            mensaje=cfg["frases"][0], btn_script_txt={"pnx":"Analizar la tostadora","xnx":"Veamos qué secretos ocultas","cpx":"Activar Protocolo BSL"}.get(cfg["key"]),
            on_script=lambda: self._accion_tarjeta_ia(cfg["key"]),
            btn_chat_txt="Abrir chat", on_chat=lambda: print("[CHAT] guardia"))

    def _vigilar_turno(self):
        try:
            from core.sistema.scs_guardia import guardia_actual
            actual = guardia_actual()["nombre"]
            if actual != self._ia_turno:
                self.cambiar_turno(actual)
        except Exception:
            pass
        self.after(30000, self._vigilar_turno)

    def cambiar_turno(self, ia_turno: str):
        self._ia_turno = ia_turno
        cfg = self.TURNOS.get(ia_turno, self.TURNOS["PrimeNodeX"])
        col = cfg["color"]

        self.turno_lbl.configure(text=cfg["titulo"], text_color=col)
        self.dock.set_turno(ia_turno)
        self.cards_grid.set_turno(ia_turno)
        self.monitor.set_theme(col, f"BSL_MONITOR // GENESIS · {ia_turno.upper()}")
        self.footer_dot.configure(text_color=col)
        self.tip_btn.configure(text_color=col)
        self._reconstruir_ticker()

    def _reconstruir_ticker(self):
        cfg = self.TURNOS[self._ia_turno]
        sigla = cfg["key"].upper()
        frases = cfg["frases"]
        bloques = []
        for _ in range(3):
            frase = frases[self._frase_idx % len(frases)]
            tip = self.TIPS[self._tip_idx % len(self.TIPS)]
            self._frase_idx += 1
            self._tip_idx += 1
            bloques.append(f"{sigla} EN GUARDIA  ·  {frase}  ·  TIP: {tip}")
        raw = "   ·   ".join(bloques) + "   ·   "
        self._ticker_texto = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "", raw)
        self._ticker_pos = 0

    def _desplazar_footer(self):
        if not self.winfo_exists():
            return
        texto = self._ticker_texto or "SCS | SYSTEM ONLINE  ·  "
        if self._ticker_pos >= len(texto):
            self._reconstruir_ticker()
            texto = self._ticker_texto

        ancho_px = max(300, self.footer_label.winfo_width())
        max_chars = max(45, int(ancho_px / 6.3))
        ventana = (texto + texto)[self._ticker_pos:self._ticker_pos + max_chars]
        self.footer_label.configure(text=ventana)
        self._ticker_pos += 1
        self.after(220, self._desplazar_footer)

    def _cambiar_pantalla(self, key: str):
        print(f"[NAV] Cambiando a sector: {key}")
        en_resumen = key in ("genesis", "extras")
        if hasattr(self, "dock"):
            self.dock.ver_asistencia(en_resumen)
        if not en_resumen and self._chat_asistencia and self._chat_asistencia.winfo_exists():
            self._chat_asistencia.cerrar()
        if not hasattr(self, "genesis_area"):
            return
        if not hasattr(self, "_pantallas"):
            self._pantallas = {}
            self._pantalla_actual = "genesis"
            self._genesis_hijos = list(self.genesis_area.pack_slaves())
        if key == self._pantalla_actual:
            return
        # ocultar actual
        if self._pantalla_actual == "genesis":
            for w in self._genesis_hijos:
                w.pack_forget()
        elif self._pantalla_actual in self._pantallas:
            self._pantallas[self._pantalla_actual].pack_forget()
        # mostrar destino
        if key == "genesis":
            for w in self._genesis_hijos:
                w.pack(fill="x" if w is not self._genesis_hijos[-1] else "both",
                       expand=(w is self._genesis_hijos[-1]), padx=12, pady=4)
        else:
            if key not in self._pantallas:
                # Interfaz nueva. Las pantallas anteriores siguen en TrinityOX/<ia>/ui
                # hasta conectar aquí sus scripts y su chat.
                clases = {}
                try:
                    from TrinityOX.pnx.ui.pantalla import PrimeNodeXFrame; clases["pnx"] = PrimeNodeXFrame
                except Exception as e: print("[PNX]", e)
                try:
                    from TrinityOX.xnx.ui.pantalla import XentinelXFrame; clases["xnx"] = XentinelXFrame
                except Exception as e: print("[XNX]", e)
                try:
                    from TrinityOX.cpx.ui.pantalla import CypherXFrame; clases["cpx"] = CypherXFrame
                except Exception as e: print("[CPX]", e)
                try:

                    if key == "extras":
                        from ui.screens.kernel_frame.pantalla import KernelWorkspaceView
                        self._pantallas[key] = KernelWorkspaceView(
                            self.genesis_area, on_back=lambda: self._cambiar_pantalla("genesis"))
                    else:
                        from TrinityOX.shared.ui.agent_workspace import AgentWorkspaceView
                        self._pantallas[key] = AgentWorkspaceView(self.genesis_area, agente_key=key)
                except Exception as e: print("[INTERFAZ]", key, e)
            if key in self._pantallas:
                self._pantallas[key].pack(fill="both", expand=True, padx=4, pady=4)
        try:
            if not hasattr(self, "_transicion"):
                from TrinityOX.cerberox.core.ui.enters.cvt_overlay import CerberusTransitionOverlay
                self._transicion = CerberusTransitionOverlay(self.genesis_area)
            nombres = {"genesis":"GÉNESIS","pnx":"PrimeNodeX","xnx":"XentinelX","cpx":"CypherX","extras":"KERNEL"}
            self._transicion.mostrar(nombres.get(key, key))
            self._transicion.lift(); self.update_idletasks(); self.after(180, lambda: self._transicion.ocultar(suave=True))
        except Exception as e:
            print("[TRANSICION]", e)
        try:
            if not hasattr(self, "_transicion"):
                from TrinityOX.cerberox.core.ui.enters.cvt_overlay import CerberusTransitionOverlay
                self._transicion = CerberusTransitionOverlay(self.genesis_area)
            nombres = {"genesis":"GÉNESIS","pnx":"PrimeNodeX","xnx":"XentinelX","cpx":"CypherX","extras":"KERNEL"}
            self._transicion.mostrar(nombres.get(key, key))
            self._transicion.lift(); self.update_idletasks(); self.after(180, lambda: self._transicion.ocultar(suave=True))
        except Exception as e:
            print("[TRANSICION]", e)
        try:
            if not hasattr(self, "_transicion"):
                from TrinityOX.cerberox.core.ui.enters.cvt_overlay import CerberusTransitionOverlay
                self._transicion = CerberusTransitionOverlay(self.genesis_area)
            nombres = {"genesis":"GÉNESIS","pnx":"PrimeNodeX","xnx":"XentinelX","cpx":"CypherX","extras":"KERNEL"}
            self._transicion.mostrar(nombres.get(key, key))
            self._transicion.lift(); self.update_idletasks(); self.after(180, lambda: self._transicion.ocultar(suave=True))
        except Exception as e:
            print("[TRANSICION]", e)
        self._pantalla_actual = key
        self.monitor.set_theme(self.TURNOS[self._ia_turno]["color"],
            f"BSL_MONITOR // {key.upper()} · {self._ia_turno.upper()}")

    def _pedir_salida(self):
        try:
            from core.ia.sonido_ia import sonar
            sonar("salir")
        except Exception:
            pass
        if not hasattr(self, "_modal_salida"):
            self._modal_salida = TacticalExitModal(self, on_confirm=self._cerrar_sesion)
        self._modal_salida.mostrar()

    def _cerrar_sesion(self):
        self.dock.stop()
        self.monitor.stop()
        if self._on_exit:
            self._on_exit()

    def _loop_metricas(self):
        if not self.winfo_exists():
            return
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=None)
            mem = psutil.virtual_memory()
            ram_used, ram_total = mem.used/1073741824, mem.total/1073741824
        except Exception:
            cpu, ram_used, ram_total = 0, 0, 8.0
        if not hasattr(self, "_red_vivo"):
            try:
                from core.red.red_en_vivo import RedEnVivo
                self._red_vivo = RedEnVivo()
            except Exception:
                self._red_vivo = None
            self._superficie = ("SUPERFICIE [VPN DESACTIVADA]", "#ef4444")
            self._contador_red = 0
        rx = tx = 0.0; iface = "wlan0"
        if self._red_vivo:
            try: rx, tx, iface = self._red_vivo.velocidades()
            except Exception: pass
        self._contador_red += 1
        if self._contador_red % 5 == 1:
            import threading
            def _hilo():
                try:
                    from core.red.red_en_vivo import estado_tor_vpn
                    clave, color, _t = estado_tor_vpn()
                    texto = {"superficie":"SUPERFICIE [VPN DESACTIVADA]","vpn":"SUPERFICIE [VPN ACTIVA]","tor":"TOR [VPN DESACTIVADA]","tor_vpn":"TOR [VPN ACTIVA]"}.get(clave, clave)
                    self._superficie = (texto, color)
                    if not hasattr(self, "_detector_red"):
                        from core.red.red_transiciones import DetectorRed
                        self._detector_red = DetectorRed(confirmaciones=2, cooldown=300)
                    guardia = self.TURNOS[self._ia_turno]["key"]
                    for ev in self._detector_red.alimentar(clave, guardia=guardia):
                        try:
                            from core.ia.sonido_ia import sonar; sonar(ev["sonido"])
                        except Exception: pass
                        nombre = {"pnx":"PrimeNodeX","xnx":"XentinelX","cpx":"CypherX"}.get(ev["ia"], "PrimeNodeX")
                        self.after(0, lambda n=nombre, m=ev["mensaje"]: self.toasts.mostrar(agente=n, titulo="CAMBIO DE RED", mensaje=m))
                except Exception: pass
            threading.Thread(target=_hilo, daemon=True).start()
        if self._contador_red == 20:
            import threading
            def _onion():
                try:
                    from core.red.sensor_onion_tarjeta import VigilanteOnion
                    if not hasattr(self, "_vigilante_onion"): self._vigilante_onion = VigilanteOnion()
                    d = self._vigilante_onion.revisar()
                    if d["accion"] == "tarjeta":
                        self.after(0, lambda m=d["mensaje"]: self.toasts.mostrar(agente="CypherX", titulo="TRÁFICO .ONION", mensaje=m or "Actividad .onion detectada."))
                except Exception: pass
            threading.Thread(target=_onion, daemon=True).start()
        self.dock.update_metrics(cpu_pct=cpu, ram_used_gb=round(ram_used,1), ram_total_gb=round(ram_total,1),
            rx_kbps=round(rx,2), tx_kbps=round(tx,2), iface=iface,
            surface_text=self._superficie[0], surface_color=self._superficie[1])
        self.after(1000, self._loop_metricas)

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.title("TrinityOX — Genesis Citadel")
    app.geometry("1200x720")

    dash = GenesisCitadelFrame(app, turno="PrimeNodeX", on_exit=app.destroy)
    dash.pack(fill="both", expand=True)

    app.bind("<Tab>", lambda e: (dash.dock.toggle_dock(), "break"))
    app.mainloop()
