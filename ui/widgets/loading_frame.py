"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     loading_frame.py
@Description: pantalla de carga cerberus
============================================================
"""
import customtkinter as ctk
from core.theme_manager import ThemeManager
from core.phrases_manager import PhraseManager

class Cerberus(ctk.CTkFrame):
    def __init__(self, master, on_complete_callback):
        super().__init__(master)
        self.on_complete_callback = on_complete_callback
        
        # Configuración visual
        self.configure(fg_color="transparent")
        
        # Título de Estado
        profile = ThemeManager.get_ai_profile("primenodex")
        self.lbl_status = ctk.CTkLabel(
            self,
            text="CERBERUS: INICIALIZANDO SISTEMA...",
            font=("JetBrains Mono", 18, "bold"),
            text_color=profile.get("primary")
        )
        
        self.lbl_status.pack(pady=(100, 20))

        # Barra de progreso (Estilo PrimeNodeX)
        self.progress = ctk.CTkProgressBar(self, width=400, mode="indeterminate")
        self.progress.pack(pady=10)
        self.progress.configure(progress_color=ThemeManager.get_ai_color("primenodex", "primary"))
        self.progress.start()

        # Consola de logs (donde veremos el output de los scripts)
        self.console = ctk.CTkTextbox(self, width=500, height=150, fg_color="#050505", border_width=1)
        self.console.pack(pady=20)
        self.console.configure(state="disabled") # Solo lectura para el usuario

        # Iniciar el proceso de seguridad
        self.run_security_scan()

    def update_console(self, text):
        self.console.configure(state="normal")
        self.console.insert("end", f"> {text}\n")
        self.console.see("end")
        self.console.configure(state="disabled")

    def run_security_scan(self):
        # Ejecutamos el script de inicio
        self.update_console("SYSTEM: Initializing Security Protocol...")
        
        ias = ["PrimeNodeX", "XentinelX", "CypherX"]
        for i, ia in enumerate(ias):
            # Mensaje de inicialización
            delay = 1500 + (i * 1500)
            self.after(delay, lambda ia=ia: self.update_console(f"LOADING {ia.upper()} MODULE..."))
            
            # Frase aleatoria de la IA
            self.after(delay + 800, lambda ia=ia: self.update_console(f"{ia}: '{PhraseManager.get_random_phrase(ia)}'"))
        # 3. Finalizar
            self.after(6000, self.start_bash_execution)
        
    def start_bash_execution(self):
        from core.script_executor import ScriptExecutor
        from core.resource_manager import Scripts
        
        self.update_console("SYSTEM: Executing Core_Security.sh...")
        ScriptExecutor.run_script(Scripts.CORE_SECURITY, self.update_console)
        self.after(6500, self.finish_sequence)
        
    def finish_sequence(self):
        self.progress.stop()
        self.on_complete_callback()