
"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     login_frame.py
@Description: marco de inicio de sesión
============================================================
"""
import customtkinter as ctk
from core.auth_manager import AuthManager

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green") 

class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_success):
        super().__init__(master, fg_color="#0a0a0a") 
        self.on_success = on_success
        
        # Etiqueta de título
        self.titulo = ctk.CTkLabel(self, text="¡Bienvenido!", font=("Roboto", 24, "bold"))
        self.titulo.pack(pady=(40, 20))
        
        # 1. Campo para el usuario
        self.user_entry = ctk.CTkEntry(self, placeholder_text="Usuario", width=250, height=40)
        self.user_entry.pack(pady=10)
        
        # 2. Campo para la contraseña
        self.entry = ctk.CTkEntry(self, placeholder_text="Contraseña", width=250, height=40, show="*")
        self.entry.pack(pady=10)
        
        # Botón — CORREGIDO: antes era texto blanco sobre botón claro
        # y "Ingresar" casi no se leía. Ahora es verde con texto negro.
        self.btn = ctk.CTkButton(self, text="Ingresar", width=250, height=40,
                                 fg_color="#00ff00", hover_color="#00cc00",
                                 text_color="black",
                                 font=("Roboto", 16, "bold"),
                                 command=self.verify)
        self.btn.pack(pady=30)
        
        # Label para feedback de error
        self.label = ctk.CTkLabel(self, text="Validar Credenciales", font=("JetBrains Mono", 14))
        self.label.pack(pady=40)

    def verify(self):
        username = self.user_entry.get()
        password = self.entry.get()
        
        success, message = AuthManager.verify_access(username, password)
        
        if success:
            self.on_success()
        else:
            # Aquí puedes poner un mensaje de error estilo Cyberpunk
            self.label.configure(text=f"ACCESSO DENEGADO: {message}", text_color="red")