"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     app.py
@Description: contenedor principal de la aplicación
============================================================
"""

import customtkinter as ctk
ctk.set_appearance_mode('dark')
from ui.login_frame import LoginFrame
from ui.widgets.carga.loading_frame import Cerberus
from ui.dashboard_frame import DashboardFrame

class BigShadowApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("1200x720")
        self.minsize(1100, 650)
        self.title("BigShadow Labs - Core System")
        
        self.current_frame = None
        self.show_login()

    def clear_screen(self):
        if self.current_frame:
            self.current_frame.destroy()

    def show_login(self):
        self.clear_screen()
        try:
            from core.sistema.config_turnos import obtener_turno_actual
            from ui.widgets.efectos.marco_pantalla import MarcoPantallaTactica
            self._marco = MarcoPantallaTactica(self, turno=obtener_turno_actual())
            self._marco.place(relx=0, rely=0, relwidth=1, relheight=1)
        except Exception:
            self._marco = None
        self.current_frame = LoginFrame(self, on_success=self.show_loading)
        self.current_frame.configure(fg_color="transparent")
        self.current_frame.pack(fill="both", expand=True)
        self.current_frame.lift()

    def show_loading(self):
        self.clear_screen()
        # Cerberus espera un callback para cuando termine
        self.current_frame = Cerberus(self, on_complete_callback=self.show_dashboard)
        self.current_frame.pack(fill="both", expand=True)

    def show_dashboard(self):
        self.clear_screen()
        self.current_frame = DashboardFrame(self, show_frame_callback=None, 
        on_logout=self.show_login,
        on_exit=self.salir_app)
        self.current_frame.pack(fill="both", expand=True)
    
    def salir_app(self):
        self.destroy()

if __name__ == "__main__":
    app = BigShadowApp()
    app.mainloop()






