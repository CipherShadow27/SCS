"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     cerberus_keygen_scs.py
 @Description: Pantalla independiente Cerberus: generacion
               QR 2FA y recuperacion FIXER.
============================================================
"""

import datetime
import customtkinter as ctk
from TrinityOX.cerberox.core.ui.enters.cerberus_gate_scs import CerberusGateFrame
from core.ia.cpx_kernel_scs import CypherKernel
from ui.widgets.entradas.scs_glyphs import forjar_glifo

class CerberusKeygenApp(ctk.CTk):
    """Orquestador principal del Candado Cerberus // Núcleo CypherX."""

    def __init__(self):
        super().__init__()
        self.title("BSL // CERBERUS_KEYGEN — CYPHERX GUARDIAN")
        self.configure(fg_color="#050608")

        # --- CONFIGURACIÓN DE SEGURIDAD ---
        self.tiempo_inactividad = 300  # Segundos (5 min; cambia a 15 para pruebas rápidas)
        self.timer_inactividad = None
        self.perimetro_abierto = False

        # Contenedores principales
        self.contenedor_gate = None
        self.contenedor_nucleo = None
        self.consola_cypher = None

        # Instancia de auditoría para eventos de sesión
        self.kernel_auditoria = CypherKernel()
        self.ico_escudo_rojo = forjar_glifo("cerberus_escudo", "#e61938", 18)

        # Monitoreo global de actividad del operador
        self.bind_all("<Key>", self._reiniciar_vigilancia)
        self.bind_all("<Motion>", self._reiniciar_vigilancia)
        self.bind_all("<Button>", self._reiniciar_vigilancia)

        self.desplegar_cerberus_gate()

    def desplegar_cerberus_gate(self, alerta_motivo: str = None):
        """Sella la aplicación y despliega el guardián de 3 cabezas en rojo táctico."""
        self.perimetro_abierto = False
        if self.timer_inactividad:
            self.after_cancel(self.timer_inactividad)
            self.timer_inactividad = None

        # Destruir interfaz interna si estaba abierta
        if self.contenedor_nucleo is not None:
            self.contenedor_nucleo.destroy()
            self.contenedor_nucleo = None

        # Cerrar modales flotantes abiertos
        for widget in self.winfo_children():
            if isinstance(widget, ctk.CTkToplevel):
                widget.destroy()

        self.geometry("640x680")

        self.contenedor_gate = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedor_gate.pack(fill="both", expand=True, padx=20, pady=15)

        # 1. Panel central CerberusGate conectado al callback de logs en vivo
        self.gate = CerberusGateFrame(
            master=self.contenedor_gate,
            al_autenticar=self.desplegar_nucleo_cypher,
            callback_log_ui=self.registrar_en_consola
        )
        self.gate.pack(fill="x", pady=(5, 10))

        # 2. Mini-terminal en vivo de CypherX & XentinelX
        marco_log = ctk.CTkFrame(
            self.contenedor_gate, fg_color="#090a0f", border_width=1, border_color="#4c0519", corner_radius=8
        )
        marco_log.pack(fill="both", expand=True, pady=(0, 5))

        barra_log = ctk.CTkFrame(marco_log, fg_color="transparent")
        barra_log.pack(fill="x", padx=12, pady=(6, 2))

        ctk.CTkLabel(
            barra_log, text="● CYPHERX // TELEMETRÍA EN VIVO",
            font=("Consolas", 9, "bold"), text_color="#e61938"
        ).pack(side="left")

        self.consola_cypher = ctk.CTkTextbox(
            marco_log, height=85, fg_color="#050608", text_color="#cbd5e1",
            font=("Consolas", 10), border_width=0, state="disabled"
        )
        self.consola_cypher.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Mensajes iniciales según estado
        if alerta_motivo:
            self.gate.lbl_subtitulo.configure(text=alerta_motivo, text_color="#e61938")
            self.registrar_en_consola("CypherX", f"CONTRAMEDIDA: {alerta_motivo}")
        else:
            self.registrar_en_consola("CypherX", "Perímetro sellado. Tres fauces en guardia.")
            self.registrar_en_consola("XentinelX", "Monitoreando vectores de acceso e ingeniería social.")

    def registrar_en_consola(self, agente: str, mensaje: str):
        """Escribe eventos de CypherX, XentinelX o PrimeNodeX en la terminal inferior."""
        if not self.consola_cypher or not self.consola_cypher.winfo_exists():
            return

        hora = datetime.datetime.now().strftime("%H:%M:%S")
        linea = f"[{hora}] > {agente}: {mensaje}\n"

        self.consola_cypher.configure(state="normal")
        self.consola_cypher.insert("end", linea)
        self.consola_cypher.see("end")
        self.consola_cypher.configure(state="disabled")

    def desplegar_nucleo_cypher(self):
        """Interfaz principal tras superar las 3 cabezas de Cerberus."""
        self.perimetro_abierto = True

        if self.contenedor_gate is not None:
            self.contenedor_gate.destroy()
            self.contenedor_gate = None

        self.geometry("920x600")

        self.contenedor_nucleo = ctk.CTkFrame(
            self, fg_color="#0c0d12", border_width=2, border_color="#e61938", corner_radius=10
        )
        self.contenedor_nucleo.pack(fill="both", expand=True, padx=16, pady=16)

        # Barra superior táctico-militar
        header = ctk.CTkFrame(self.contenedor_nucleo, fg_color="#07080b", corner_radius=6)
        header.pack(fill="x", padx=16, pady=16)

        ctk.CTkLabel(
            header, text="  BSL // CYPHERX — NÚCLEO DE DEFENSA ACTIVO",
            image=self.ico_escudo_rojo, compound="left",
            font=("Consolas", 13, "bold"), text_color="#e61938"
        ).pack(side="left", padx=14, pady=10)

        ctk.CTkButton(
            header, text="[ SELLAR PERÍMETRO ]", width=165, height=30,
            fg_color="#2a0a10", hover_color="#e61938", border_width=1, border_color="#e61938",
            text_color="#ffffff", font=("Consolas", 11, "bold"), corner_radius=4,
            command=self._sellado_manual
        ).pack(side="right", padx=14, pady=10)

        # Área central lista para tus módulos de ciberseguridad
        zona_trabajo = ctk.CTkFrame(
            self.contenedor_nucleo, fg_color="#07080b", border_width=1, border_color="#27272a", corner_radius=8
        )
        zona_trabajo.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        ctk.CTkLabel(
            zona_trabajo, text="CERBERUS DESBLOQUEADO // ESPACIO DE OPERACIONES",
            font=("Consolas", 15, "bold"), text_color="#ffffff"
        ).pack(pady=(60, 8))

        ctk.CTkLabel(
            zona_trabajo, text="Aquí puedes montar los paneles de análisis de TrinityOX, CypherX y XentinelX.",
            font=("Consolas", 11), text_color="#94a3b8"
        ).pack()

        self._reiniciar_vigilancia()

    def _reiniciar_vigilancia(self, event=None):
        """Reinicia el contador de auto-bloqueo ante cualquier actividad."""
        if not self.perimetro_abierto:
            return
        if self.timer_inactividad:
            self.after_cancel(self.timer_inactividad)
        self.timer_inactividad = self.after(
            self.tiempo_inactividad * 1000, self._ejecutar_sellado_inactividad
        )

    def _ejecutar_sellado_inactividad(self):
        if not self.perimetro_abierto:
            return
        self.kernel_auditoria.xentinel.warning(
            f"PERÍMETRO SELLADO POR INACTIVIDAD ({self.tiempo_inactividad}s)"
        )
        self.desplegar_cerberus_gate(alerta_motivo="SESIÓN EXPIRADA · INACTIVIDAD DETECTADA")

    def _sellado_manual(self):
        self.kernel_auditoria.xentinel.info("PERÍMETRO SELLADO MANUALMENTE POR EL OPERADOR")
        self.desplegar_cerberus_gate(alerta_motivo="PERÍMETRO SELLADO · GUARDIA ACTIVA")

if __name__ == "__main__":
    app = CerberusKeygenApp()
    app.mainloop()
