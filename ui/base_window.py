"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     base_window.py
@Description:   conexiones
============================================================
"""
import customtkinter as ctk
# Importamos tus frames reales
from ui.widgets.loading_frame import Cerberus
from ui.dashboard_frame import DashboardFrame

class SCSApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Shadow Core Security | BSL")
        self.geometry("1100x580")
        
        # Contenedor padre
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        
        self.frames = {}
        
        # 1. REGISTRAMOS LOS FRAMES REALES
        # Cerberus recibe un callback: cuando termine, llama a show_frame("dashboard")
        self.frames["loading"] = Cerberus(self.container, lambda: self.show_frame("dashboard"))
        self.frames["dashboard"] = DashboardFrame(self.container, self.show_frame)
        
        # 2. INICIAMOS EL FLUJO MOSTRANDO CERBERUS
        self.show_frame("loading")

    def show_frame(self, frame_name):
        # Ocultar todos los frames
        for frame in self.frames.values():
            frame.pack_forget()
        
        # Mostrar el seleccionado
        if frame_name in self.frames:
            self.frames[frame_name].pack(fill="both", expand=True)