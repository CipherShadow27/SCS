"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     app.py
@Description: Contenedor principal y orquestador de flujo
============================================================
"""

import os
import time
from pathlib import Path
import customtkinter as ctk
ctk.set_appearance_mode('dark')
from ui.cp_login_frame import CerberusPerimeterFrame
from ui.widgets.carga.cv_loading_frame import CerberusVeilFrame
from ui.tnxc_dashboard_frame import GenesisCitadelFrame as DashboardFrame
from core.ia.cpx_kernel_scs import CypherKernel


class BigShadowApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("1200x720")
        self.minsize(1100, 650)
        self.title("BigShadow Labs - Core System")

        # --- CONTROL DE INACTIVIDAD GLOBAL ---
        self.tiempo_inactividad = int(os.getenv("SCS_INACTIVIDAD", "300"))  # 5 minutos (ajusta según necesites)
        self._timer_inactividad = None
        self._sesion_activa = False
        self.operador_actual = None
        self._auditoria = CypherKernel()

        self.current_frame = None
        self._marco = None

        # Detectar actividad del operador en toda la ventana
        self.bind_all("<Key>", self._reiniciar_inactividad)
        self.bind_all("<Motion>", self._reiniciar_inactividad)
        self.bind_all("<Button>", self._reiniciar_inactividad)

        self.show_login()

    def clear_screen(self):
        if self.current_frame is not None:
            self.current_frame.destroy()
            self.current_frame = None
        if getattr(self, "_marco", None) is not None:
            self._marco.destroy()
            self._marco = None

    def show_login(self, motivo_alerta: str = None):
        self._sesion_activa = False
        if self._timer_inactividad:
            self.after_cancel(self._timer_inactividad)
            self._timer_inactividad = None

        self.clear_screen()

        # LoginFrame ya construye su propio MarcoPantallaTactica y CerberusGateFrame
        self.current_frame = CerberusPerimeterFrame(self, on_success=self.show_loading)
        self.current_frame.pack(fill="both", expand=True)
        self.update_idletasks()
        self.after(300, self._warmup)

        # Si viene de un auto-bloqueo por inactividad, notificar en la terminal y tarjeta
        if motivo_alerta and hasattr(getattr(self.current_frame, "_tarjeta", None), "lbl_subtitulo"):
            self.current_frame._tarjeta.lbl_subtitulo.configure(
                text=motivo_alerta, text_color="#EF4444"
            )
            self.current_frame._reportar_a_terminal("CypherX", f"CONTRAMEDIDA: {motivo_alerta}")

    def _warmup(self):
        try:
            from PIL import Image
            for ruta in Path("assets/images/trinityox").rglob("*.png"):
                Image.open(ruta).convert("RGBA").load()
            import ui.screens.pnx, ui.screens.xnx, ui.screens.cpx, ui.screens.extras
        except Exception:
            pass

    def show_loading(self, operador: str = "root"):
        self.operador_actual = operador
        self.clear_screen()
        self._velo_inicio = time.monotonic()
        self.current_frame = CerberusVeilFrame(self, on_complete_callback=self.show_dashboard)
        self.current_frame.pack(fill="both", expand=True)
        self.current_frame.lift()
        self.update_idletasks()
        def _precargar():
            self._dashboard_precargado = DashboardFrame(
                self, show_frame_callback=None,
                on_logout=self._cerrar_sesion_manual, on_exit=self.salir_app)
            self.current_frame.lift()
            self.update_idletasks()
        self.after(60, _precargar)

    def show_dashboard(self):
        espera = 3.0 - (time.monotonic() - getattr(self, "_velo_inicio", 0))
        if espera > 0:
            self.after(int(espera * 1000), self.show_dashboard)
            return
        velo, self.current_frame = self.current_frame, None
        if velo is not None:
            velo.destroy()
        self._sesion_activa = True
        self.current_frame = self._dashboard_precargado
        self.current_frame.pack(fill="both", expand=True)
        self.update_idletasks()
        self._reiniciar_inactividad()

    def _reiniciar_inactividad(self, event=None):
        if not self._sesion_activa:
            return
        if self._timer_inactividad:
            self.after_cancel(self._timer_inactividad)
        self._timer_inactividad = self.after(
            self.tiempo_inactividad * 1000, self._bloquear_por_inactividad
        )

    def _bloquear_por_inactividad(self):
        if not self._sesion_activa:
            return
        self._auditoria.xentinel.warning(
            f"SESIÓN EXPIRADA POR INACTIVIDAD ({self.tiempo_inactividad}s) | Operador: {self.operador_actual}"
        )
        self.show_login(motivo_alerta="SESIÓN EXPIRADA · INACTIVIDAD")

    def _cerrar_sesion_manual(self):
        self._auditoria.xentinel.info(f"PERÍMETRO SELLADO POR OPERADOR: {self.operador_actual}")
        self.show_login(motivo_alerta="PERÍMETRO SELLADO · GUARDIA ACTIVA")

    def salir_app(self):
        self.destroy()

if __name__ == "__main__":
    app = BigShadowApp()
    app.mainloop()
