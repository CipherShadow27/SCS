"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:    cerberus_gate_scs .py
 @Description:  panel de seguridada para SCS - Panel Central
 ============================================================
"""

import random
import customtkinter as ctk

from ui.widgets.entradas.glyphs_scs import forjar_glifo
from core.ia.cpx_kernel_scs import CypherKernel

class CerberusGateFrame(ctk.CTkFrame):
    """Panel central de autenticación para BigShadow Labs // TrinityOX."""

    def __init__(self, master, al_autenticar, callback_log_ui=None, **kwargs):
        super().__init__(
            master,
            fg_color="#0c0d12",
            border_width=2,
            border_color="#e61938",
            corner_radius=12,
            **kwargs
        )
        self.master = master
        self.al_autenticar = al_autenticar
        self.callback_log_ui = callback_log_ui
        self.cypher = CypherKernel()
        self.clave_visible = False
        self.perimetro_sellado = False

        # Cargar glifos vectoriales
        self.ico_operador = forjar_glifo("operador", "#e61938", 16)
        self.ico_candado = forjar_glifo("candado", "#e61938", 16)
        self.ico_totp = forjar_glifo("totp_reloj", "#00f0ff", 16)
        self.ico_qr = forjar_glifo("qr_matriz", "#00f0ff", 14)
        self.ico_alerta = forjar_glifo("xentinel_alerta", "#e61938", 15)

        self._construir_panel()

        segundos_lock = self.cypher.consultar_cuarentena()
        if segundos_lock > 0:
            self._sellar_perimetro(segundos_lock)

    def _notificar_consola_trinity(self, agente: str, mensaje: str):
        if self.callback_log_ui:
            self.callback_log_ui(agente, mensaje)

    def _vincular_focus_neon(self, entry_widget, box_widget, color_activo: str, color_reposo: str):
        """Ilumina el borde del contenedor al enfocar el cuadro de texto."""
        entry_widget.bind(
            "<FocusIn>",
            lambda e: box_widget.configure(border_color=color_activo, border_width=2)
        )
        entry_widget.bind(
            "<FocusOut>",
            lambda e: box_widget.configure(border_color=color_reposo, border_width=1)
        )

    def _construir_panel(self):
        # --- CABECERA ---
        ctk.CTkLabel(
            self, text="BSL // CERBERUS_KERNEL_V2.0",
            font=("Consolas", 10, "bold"), text_color="#64748b"
        ).pack(pady=(22, 2))

        self.lbl_titulo = ctk.CTkLabel(
            self, text="Perímetro sellado.",
            font=("Arial", 22, "bold"), text_color="#ffffff"
        )
        self.lbl_titulo.pack(pady=(0, 2))

        self.lbl_subtitulo = ctk.CTkLabel(
            self, text="TURNO NOCTURNO · CYPHERX EN GUARDIA",
            font=("Consolas", 10, "bold"), text_color="#e61938"
        )
        self.lbl_subtitulo.pack(pady=(0, 18))

        # --- CAMPO 1: CREDENCIAL // OPERADOR ---
        ctk.CTkLabel(
            self, text="CREDENCIAL · OPERADOR",
            font=("Consolas", 9, "bold"), text_color="#e61938"
        ).pack(anchor="w", padx=30, pady=(0, 3))

        self.box_user = ctk.CTkFrame(
            self, fg_color="#07080b", border_width=1, border_color="#7f1d1d", corner_radius=6
        )
        self.box_user.pack(fill="x", padx=30, pady=(0, 12))
        ctk.CTkLabel(self.box_user, text="", image=self.ico_operador).pack(side="left", padx=(12, 8), pady=4)

        self.entry_operador = ctk.CTkEntry(
            self.box_user, placeholder_text="ID_OPERADOR", border_width=0,
            fg_color="#07080b", text_color="#00f0ff", font=("Consolas", 13, "bold"), height=32
        )
        self.entry_operador.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=2)
        self._vincular_focus_neon(self.entry_operador, self.box_user, "#ff1e42", "#7f1d1d")

        # --- CAMPO 2: CLAVE // CONTRASEÑA ---
        ctk.CTkLabel(
            self, text="CLAVE · CONTRASEÑA",
            font=("Consolas", 9, "bold"), text_color="#e61938"
        ).pack(anchor="w", padx=30, pady=(0, 3))

        self.box_pass = ctk.CTkFrame(
            self, fg_color="#07080b", border_width=1, border_color="#7f1d1d", corner_radius=6
        )
        self.box_pass.pack(fill="x", padx=30, pady=(0, 4))
        ctk.CTkLabel(self.box_pass, text="", image=self.ico_candado).pack(side="left", padx=(12, 8), pady=4)

        self.entry_clave = ctk.CTkEntry(
            self.box_pass, placeholder_text="••••••••••••", show="▪", border_width=0,
            fg_color="#07080b", text_color="#ffffff", font=("Consolas", 13, "bold"), height=32
        )
        self.entry_clave.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=2)
        self._vincular_focus_neon(self.entry_clave, self.box_pass, "#ff1e42", "#7f1d1d")

        self.btn_mostrar = ctk.CTkButton(
            self, text="Mostrar", width=60, height=18, fg_color="transparent",
            hover_color="#161822", text_color="#94a3b8", font=("Consolas", 10),
            command=self._alternar_visibilidad
        )
        self.btn_mostrar.pack(anchor="e", padx=30, pady=(0, 6))

        # --- CAMPO 3: TOKEN 2FA (CERBERUS) ---
        ctk.CTkLabel(
            self, text="CERBERUS · TOKEN 2FA",
            font=("Consolas", 9, "bold"), text_color="#00f0ff"
        ).pack(anchor="w", padx=30, pady=(0, 3))

        self.box_totp = ctk.CTkFrame(
            self, fg_color="#07080b", border_width=1, border_color="#1e293b", corner_radius=6
        )
        self.box_totp.pack(fill="x", padx=30, pady=(0, 14))
        ctk.CTkLabel(self.box_totp, text="", image=self.ico_totp).pack(side="left", padx=(12, 8), pady=4)

        self.entry_totp = ctk.CTkEntry(
            self.box_totp, placeholder_text="CÓDIGO 6 DÍGITOS", border_width=0,
            fg_color="#07080b", text_color="#00f0ff", font=("Consolas", 13, "bold"), height=32
        )
        self.entry_totp.pack(side="left", fill="x", expand=True, pady=2)
        self.entry_totp.bind("<Return>", lambda e: self._iniciar_protocolo())
        self._vincular_focus_neon(self.entry_totp, self.box_totp, "#00f0ff", "#1e293b")

        self.btn_qr = ctk.CTkButton(
            self.box_totp, text="QR", image=self.ico_qr, compound="left", width=46, height=26,
            fg_color="#0f172a", hover_color="#1e293b", text_color="#00f0ff",
            font=("Consolas", 10, "bold"), command=self._abrir_modal_qr
        )
        self.btn_qr.pack(side="right", padx=6, pady=4)

        # --- TELEMETRÍA Y BARRA DE PROGRESO ---
        self.lbl_telemetria = ctk.CTkLabel(
            self, text="Validar Credenciales",
            font=("Consolas", 10), text_color="#94a3b8"
        )
        self.lbl_telemetria.pack(pady=(0, 4))

        self.barra_progreso = ctk.CTkProgressBar(
            self, width=310, height=3, fg_color="#161822", progress_color="#e61938", corner_radius=0
        )
        self.barra_progreso.set(0)
        self.barra_progreso.pack(padx=30, pady=(0, 12))

        # --- BOTÓN PRINCIPAL ---
        self.btn_verificar = ctk.CTkButton(
            self,
            text="[ VERIFICAR ] · INGRESAR",
            width=310,
            height=40,
            fg_color="#e61938",
            hover_color="#be123c",
            text_color="#090a0f",
            font=("Consolas", 12, "bold"),
            corner_radius=6,
            command=self._iniciar_protocolo
        )
        self.btn_verificar.pack(padx=30, pady=(0, 14))

        # --- PIE: RECUPERAR ACCESO FIXER ---
        self.btn_fixer = ctk.CTkButton(
            self, text="Recuperar acceso FIXER", fg_color="transparent",
            hover_color="#161822", text_color="#94a3b8", font=("Consolas", 10, "underline"),
            height=22, command=self._abrir_modal_fixer
        )
        self.btn_fixer.pack(pady=(0, 18))

    def _alternar_visibilidad(self):
        self.clave_visible = not self.clave_visible
        if self.clave_visible:
            self.entry_clave.configure(show="")
            self.btn_mostrar.configure(text="Ocultar", text_color="#e61938")
        else:
            self.entry_clave.configure(show="▪")
            self.btn_mostrar.configure(text="Mostrar", text_color="#94a3b8")

    def _iniciar_protocolo(self):
        if self.perimetro_sellado:
            return
        self.btn_verificar.configure(state="disabled", text="[ ANALIZANDO FIRMA... ]")
        self.lbl_telemetria.configure(text="CypherX: Derivando hash PBKDF2 + 2FA...", text_color="#00f0ff")
        self._animar_escaneo(0.0)

    def _animar_escaneo(self, valor):
        if valor <= 1.0:
            self.barra_progreso.set(valor)
            self.after(20, lambda: self._animar_escaneo(round(valor + 0.1, 1)))
        else:
            self._evaluar_resultado()

    def _evaluar_resultado(self):
        op = self.entry_operador.get()
        cl = self.entry_clave.get()
        tk = self.entry_totp.get()

        res = self.cypher.validar_tres_cabezas(op, cl, tk)

        if res["estado"] == "CONCEDIDO":
            self._notificar_consola_trinity("CypherX", "Firma confirmada. Cifrando canal de enlace...")
            self._animar_cifrado_exito(paso=0)

        elif res["estado"] == "DENEGADO":
            self.entry_clave.delete(0, "end")
            self.entry_totp.delete(0, "end")
            restantes = res["restantes"]
            self.configure(border_color="#ff1e42")
            self.barra_progreso.configure(progress_color="#e61938")
            self.lbl_telemetria.configure(
                text=f"XentinelX: Firma inválida ({restantes} intentos antes de sello)", text_color="#e61938"
            )
            self.btn_verificar.configure(
                state="normal", text="[ REINTENTAR ] · INGRESAR", fg_color="#e61938"
            )
            self._notificar_consola_trinity("XentinelX", f"Anomalía en credenciales. Intentos restantes: {restantes}")
            self._animar_temblor()

        elif res["estado"] == "SELLADO":
            self.entry_clave.delete(0, "end")
            self.entry_totp.delete(0, "end")
            self._notificar_consola_trinity("CypherX", "ALERTA ROJA: Perímetro sellado por fuerza bruta.")
            self._animar_temblor()
            self._sellar_perimetro(res["segundos"])

    def _animar_cifrado_exito(self, paso: int):
        """Efecto de codificación hexadecimal en los campos antes de abrir el núcleo."""
        glifos_hex = "0123456789ABCDEF#$%&@*"
        if paso < 10:
            self.entry_clave.configure(show="")
            for entry, largo in [(self.entry_operador, 12), (self.entry_clave, 16), (self.entry_totp, 6)]:
                entry.delete(0, "end")
                entry.insert(0, "".join(random.choice(glifos_hex) for _ in range(largo)))

            self.lbl_telemetria.configure(
                text=f"CIFRANDO SESIÓN AES-256 // {random.randint(1000, 9999)}X", text_color="#00f0ff"
            )
            self.after(45, lambda: self._animar_cifrado_exito(paso + 1))
        else:
            # Limpiar campos y mostrar confirmación final verde/cian
            self.entry_operador.delete(0, "end")
            self.entry_clave.delete(0, "end")
            self.entry_totp.delete(0, "end")

            self.configure(border_color="#10b981")
            self.box_user.configure(border_color="#10b981")
            self.box_pass.configure(border_color="#10b981")
            self.box_totp.configure(border_color="#10b981")
            self.barra_progreso.configure(progress_color="#10b981")
            self.lbl_titulo.configure(text="Acceso concedido.")
            self.lbl_subtitulo.configure(text="PRIMENODEX · CANAL CIFRADO ACTIVO", text_color="#10b981")
            self.lbl_telemetria.configure(text="Identidad verificada por Cerberus.", text_color="#10b981")
            self.btn_verificar.configure(
                text="[ ENLACE SEGURO ESTABLECIDO ]", fg_color="#10b981", text_color="#090a0f"
            )
            self.after(450, self.al_autenticar)

    def _animar_temblor(self, idx: int = 0):
        """Sacude horizontalmente el panel al detectar credenciales inválidas."""
        desplazamientos = [-12, 12, -9, 9, -6, 6, -3, 3, 0]
        if idx < len(desplazamientos):
            offset = desplazamientos[idx]
            self.pack_configure(padx=(20 + offset, 20 - offset))
            self.after(30, lambda: self._animar_temblor(idx + 1))
        else:
            self.pack_configure(padx=0)

    def _sellar_perimetro(self, segundos: int):
        self.perimetro_sellado = True
        self.configure(border_color="#e61938")
        self.entry_operador.configure(state="disabled")
        self.entry_clave.configure(state="disabled")
        self.entry_totp.configure(state="disabled")
        self.btn_verificar.configure(state="disabled", fg_color="#2a0a10", text_color="#e61938")
        self._contar_cuarentena(segundos)

    def _contar_cuarentena(self, restantes: int):
        if not self.perimetro_sellado:
            return
        if restantes > 0:
            self.lbl_subtitulo.configure(text="INTRUSIÓN DETECTADA · CONTRAMEDIDA ACTIVA", text_color="#e61938")
            self.lbl_telemetria.configure(text=f"XentinelX rastreando vector... Espera {restantes}s", text_color="#e61938")
            self.btn_verificar.configure(text=f"[ BLOQUEADO · {restantes}s ]")
            self.barra_progreso.set(restantes / self.cypher.cuarentena_segundos)
            self.after(1000, lambda: self._contar_cuarentena(restantes - 1))
        else:
            self._restaurar_guardia()

    def _restaurar_guardia(self):
        self.perimetro_sellado = False
        self.barra_progreso.set(0)
        self.lbl_subtitulo.configure(text="TURNO NOCTURNO · CYPHERX EN GUARDIA", text_color="#e61938")
        self.lbl_telemetria.configure(text="Validar Credenciales", text_color="#94a3b8")
        self.entry_operador.configure(state="normal")
        self.entry_clave.configure(state="normal")
        self.entry_totp.configure(state="normal")
        self.btn_verificar.configure(
            state="normal", text="[ VERIFICAR ] · INGRESAR", fg_color="#e61938", text_color="#090a0f"
        )

    def _abrir_modal_qr(self):
        modal = ctk.CTkToplevel(self)
        modal.title("CERBERUS 2FA // VINCULACIÓN")
        modal.geometry("310x350")
        modal.configure(fg_color="#090a0f")
        modal.transient(self.winfo_toplevel())

        box = ctk.CTkFrame(modal, fg_color="#0c0d12", border_width=2, border_color="#00f0ff", corner_radius=8)
        box.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(
            box, text="SINCRONIZAR TOKEN CERBERUS", font=("Consolas", 11, "bold"), text_color="#00f0ff"
        ).pack(pady=(14, 8))

        qr_pil = self.cypher.generar_qr_vinculacion()
        qr_ctk = ctk.CTkImage(light_image=qr_pil, dark_image=qr_pil, size=(195, 195))
        lbl_qr = ctk.CTkLabel(box, text="", image=qr_ctk)
        lbl_qr.image = qr_ctk
        lbl_qr.pack(pady=6)

        ctk.CTkLabel(
            box, text=f"SEMILLA: {self.cypher.totp_semilla}", font=("Consolas", 10), text_color="#94a3b8"
        ).pack(pady=(4, 12))

        modal.update_idletasks()
        modal.lift()
        modal.focus_force()
        modal.after(100, modal.grab_set)

    def _abrir_modal_fixer(self):
        modal = ctk.CTkToplevel(self)
        modal.title("PROTOCOLO FIXER // OVERRIDE")
        modal.geometry("350x260")
        modal.configure(fg_color="#090a0f")
        modal.transient(self.winfo_toplevel())

        box = ctk.CTkFrame(modal, fg_color="#0c0d12", border_width=2, border_color="#e61938", corner_radius=8)
        box.pack(fill="both", expand=True, padx=10, pady=10)

        lbl_msg = ctk.CTkLabel(
            box, text=" ANULACIÓN FIXER (CÓDIGO 1 USO)", image=self.ico_alerta, compound="left",
            font=("Consolas", 11, "bold"), text_color="#e61938"
        )
        lbl_msg.pack(pady=(14, 8))

        entry_fixer = ctk.CTkEntry(
            box, placeholder_text="CÓDIGO FIXER (ej. FXR-8841-ALPHA)", width=285,
            fg_color="#07080b", border_color="#e61938", text_color="#ffffff", font=("Consolas", 11)
        )
        entry_fixer.pack(pady=6)

        entry_nueva = ctk.CTkEntry(
            box, placeholder_text="NUEVA CLAVE OPERADOR (MÍN. 6)", show="▪", width=285,
            fg_color="#07080b", border_color="#00f0ff", text_color="#ffffff", font=("Consolas", 11)
        )
        entry_nueva.pack(pady=6)

        def ejecutar_fixer():
            if self.cypher.protocolo_fixer_override(entry_fixer.get(), entry_nueva.get()):
                lbl_msg.configure(text=" CLAVE ROTADA // CÓDIGO QUEMADO", text_color="#10b981")
                box.configure(border_color="#10b981")
                self._notificar_consola_trinity("PrimeNodeX", "Protocolo Fixer ejecutado. Credenciales rotadas.")
                self._restaurar_guardia()
                modal.after(1000, modal.destroy)
            else:
                lbl_msg.configure(text=" ERROR: CÓDIGO INVÁLIDO O CLAVE CORTA", text_color="#e61938")

        ctk.CTkButton(
            box, text="[ EJECUTAR OVERRIDE ]", width=285, height=34,
            fg_color="#e61938", hover_color="#be123c",
            text_color="#090a0f", font=("Consolas", 11, "bold"), command=ejecutar_fixer
        ).pack(pady=(12, 12))

        modal.update_idletasks()
        modal.lift()
        modal.focus_force()
        modal.after(100, modal.grab_set)

        lbl_msg = ctk.CTkLabel(
            box, text=" ANULACIÓN FIXER (CÓDIGO 1 USO)", image=self.ico_alerta, compound="left",
            font=("Consolas", 11, "bold"), text_color="#e61938"
        )
        lbl_msg.pack(pady=(14, 8))

        entry_fixer = ctk.CTkEntry(
            box, placeholder_text="CÓDIGO FIXER (ej. FXR-8841-ALPHA)", width=285,
            fg_color="#07080b", border_color="#e61938", text_color="#ffffff", font=("Consolas", 11)
        )
        entry_fixer.pack(pady=6)

        entry_nueva = ctk.CTkEntry(
            box, placeholder_text="NUEVA CLAVE OPERADOR (MÍN. 6)", show="▪", width=285,
            fg_color="#07080b", border_color="#00f0ff", text_color="#ffffff", font=("Consolas", 11)
        )
        entry_nueva.pack(pady=6)

        def ejecutar_fixer():
            if self.cypher.protocolo_fixer_override(entry_fixer.get(), entry_nueva.get()):
                lbl_msg.configure(text=" CLAVE ROTADA // CÓDIGO QUEMADO", text_color="#10b981")
                box.configure(border_color="#10b981")
                self._notificar_consola_trinity("PrimeNodeX", "Protocolo Fixer ejecutado. Credenciales rotadas.")
                self._restaurar_guardia()
                modal.after(1000, modal.destroy)
            else:
                lbl_msg.configure(text=" ERROR: CÓDIGO INVÁLIDO O CLAVE CORTA", text_color="#e61938")

        ctk.CTkButton(
            box, text="[ EJECUTAR OVERRIDE ]", width=285, height=34,
            fg_color="#e61938", hover_color="#be123c",
            text_color="#090a0f", font=("Consolas", 11, "bold"), command=ejecutar_fixer
        ).pack(pady=(12, 12))

