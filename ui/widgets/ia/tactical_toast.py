"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.2.5-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     tactical_toast.py
@Description: Gestor de alertas con prioridad crítica 
(CPX > XNX > PNX), límite de pila y contador.
============================================================
"""

import tkinter as tk
import customtkinter as ctk

class TacticalToastManager(ctk.CTkFrame):

    NIVELES = {
        "CypherX": {"prioridad": 3, "color": "#ff2a2a", "bg": "#170709", "tag": "CPX // CONTENCIÓN CRÍTICA"},
        "XentinelX": {"prioridad": 2, "color": "#a855f7", "bg": "#11091c", "tag": "XNX // CONDUCTA & RED"},
        "PrimeNodeX": {"prioridad": 1, "color": "#00ff66", "bg": "#07140d", "tag": "PNX // AUDITORÍA"},
        "WARN": {"prioridad": 2, "color": "#f59e0b", "bg": "#171105", "tag": "OPSEC // PRECAUCIÓN"},
    }

    MAX_VISIBLES = 4
    MAX_POR_AGENTE = 2

    def __init__(self, master, monitor_shell=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.monitor_shell = monitor_shell
        self._activas = []  # Lista de _TacticalToastCard

    def mostrar(
        self,
        agente="CypherX",
        titulo="TRÁFICO .ONION DETECTADO",
        mensaje="Se detectó actividad Tor saliente sin túnel VPN activo.",
        duracion_ms=9000,
        btn_script_txt="Ejecutar / Ir a sector",
        on_script=None,
        btn_chat_txt="Abrir Deck",
        on_chat=None,
    ):
        cfg = self.NIVELES.get(agente, self.NIVELES["CypherX"])
        prio = cfg["prioridad"]
        col = cfg["color"]

        # 1. Deduplicación: si ya existe la misma alerta activa, reinicia su tiempo y sube contador
        for existente in self._activas:
            if existente.agente == agente and existente.titulo == titulo and not existente._cerrado:
                existente.incrementar_repeticion(duracion_ms)
                self._reordenar_pila()
                return

        del_mismo = [c for c in self._activas if c.agente == agente and not c._cerrado]
        if len(del_mismo) >= self.MAX_POR_AGENTE:
            del_mismo.sort(key=lambda c: c.restante_ms)
            del_mismo[0].cerrar()
        # 2. Si ya hay MAX_VISIBLES tarjetas, descarta la de menor prioridad (o la más vieja)
        if len(self._activas) >= self.MAX_VISIBLES:
            self._activas.sort(key=lambda c: (c.prioridad, c.restante_ms))
            mas_baja = self._activas[0]
            if prio >= mas_baja.prioridad:
                mas_baja.cerrar()
            else:
                return

        card = _TacticalToastCard(
            self,
            agente=agente,
            prioridad=prio,
            tag=cfg["tag"],
            titulo=titulo,
            mensaje=mensaje,
            color=col,
            bg_tint=cfg["bg"],
            duracion_ms=duracion_ms,
            btn_script_txt=btn_script_txt,
            on_script=on_script,
            btn_chat_txt=btn_chat_txt,
            on_chat=on_chat,
            on_close=self._al_cerrar,
        )
        self._activas.append(card)
        self._reordenar_pila()

    def _reordenar_pila(self):
        """Ordena visualmente: la alerta de MAYOR prioridad (ej. CypherX) queda arriba del todo."""
        if not self._activas:
            self.place_forget()
            return

        # Orden descendente por prioridad (3 = CypherX arriba, 2 = XentinelX medio, 1 = PrimeNodeX abajo)
        self._activas.sort(key=lambda c: c.prioridad, reverse=True)

        for card in self._activas:
            card.pack_forget()

        for card in self._activas:
            card.pack(side="top", fill="x", pady=(6, 0))

        self.place(x=16, rely=1.0, y=-16, anchor="sw")
        self.lift()

    def _al_cerrar(self, card):
        if card in self._activas:
            self._activas.remove(card)
        self._reordenar_pila()

class _TacticalToastCard(ctk.CTkFrame):
    def __init__(
        self,
        master,
        agente,
        prioridad,
        tag,
        titulo,
        mensaje,
        color,
        bg_tint,
        duracion_ms,
        btn_script_txt,
        on_script,
        btn_chat_txt,
        on_chat,
        on_close,
    ):
        super().__init__(
            master,
            width=370,
            fg_color=bg_tint,
            corner_radius=10,
            border_width=2,
            border_color=color,
        )
        self.agente = agente
        self.prioridad = prioridad
        self.tag = tag
        self.titulo = titulo
        self.color = color
        self.duracion_ms = duracion_ms
        self.restante_ms = duracion_ms
        self.count = 1
        self._pausado = False
        self._cerrado = False
        self._on_close = on_close

        head = ctk.CTkFrame(self, fg_color="#0b0d12", height=24, corner_radius=5)
        head.pack(fill="x", padx=6, pady=(6, 4))
        head.pack_propagate(False)

        self.tag_lbl = ctk.CTkLabel(
            head,
            text=f"● {tag}",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color=color,
        )
        self.tag_lbl.pack(side="left", padx=8)

        ctk.CTkButton(
            head,
            text="✕",
            width=20,
            height=18,
            fg_color="transparent",
            hover_color="#1c222d",
            text_color="#94a3b8",
            command=self.cerrar,
        ).pack(side="right", padx=2)

        ctk.CTkLabel(
            self,
            text=titulo,
            font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
            text_color="#f8fafc",
            anchor="w",
        ).pack(fill="x", padx=12)

        ctk.CTkLabel(
            self,
            text=mensaje,
            font=ctk.CTkFont(family="JetBrains Mono", size=9),
            text_color="#cbd5e1",
            wraplength=340,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=12, pady=(2, 8))

        if on_script or on_chat:
            btns = ctk.CTkFrame(self, fg_color="transparent", height=28)
            btns.pack(fill="x", padx=10, pady=(0, 6))
            btns.grid_columnconfigure((0, 1), weight=1, uniform="toast_btns")
            if on_script:
                span = 1 if on_chat else 2
                ctk.CTkButton(btns, text=f"▶ {btn_script_txt}", height=26, corner_radius=5,
                    font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"), fg_color=color,
                    text_color="#041008" if color == "#00ff66" else "#ffffff",
                    command=lambda: (on_script(), self.cerrar())).grid(row=0, column=0, columnspan=span, padx=(0, 4 if on_chat else 0), sticky="ew")
            if on_chat:
                col_idx = 1 if on_script else 0
                span = 1 if on_script else 2
                ctk.CTkButton(btns, text=f"💬 {btn_chat_txt}", height=26, corner_radius=5,
                    font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"), fg_color="#141923",
                    hover_color="#1f2736", border_width=1, border_color=color, text_color=color,
                    command=lambda: (on_chat(), self.cerrar())).grid(row=0, column=col_idx, columnspan=span, padx=(4 if on_script else 0, 0), sticky="ew")
        self.bar_cv = tk.Canvas(self, height=3, bg="#080a0e", highlightthickness=0)
        self.bar_cv.pack(fill="x", padx=8, pady=(0, 6))
        for w in (self, head):
            w.bind("<Enter>", lambda e: setattr(self, "_pausado", True))
            w.bind("<Leave>", lambda e: setattr(self, "_pausado", False))
        self._tick()

    def incrementar_repeticion(self, duracion_ms: int):
        self.count += 1
        self.duracion_ms = duracion_ms
        self.restante_ms = duracion_ms
        self.tag_lbl.configure(text=f"● {self.tag}  [x{self.count}]")

    def _tick(self):
        if self._cerrado or not self.winfo_exists():
            return
        w = self.bar_cv.winfo_width()
        if w > 1:
            self.bar_cv.delete("all")
            ratio = max(0.0, self.restante_ms / self.duracion_ms)
            self.bar_cv.create_rectangle(0, 0, int(w * ratio), 3, fill=self.color, outline="")

        if not self._pausado:
            self.restante_ms -= 50
            if self.restante_ms <= 0:
                self.cerrar()
                return
        self.after(50, self._tick)

    def cerrar(self):
        if not self._cerrado and self.winfo_exists():
            self._cerrado = True
            self.destroy()
            if self._on_close:
                self._on_close(self)

    def _simular_cascada_critica(self):
        # 1. Sale aviso normal de PrimeNodeX
        self.toasts.mostrar(
            agente="PrimeNodeX",
            titulo="PLAN DE AUDITORÍA LISTO",
            mensaje="Revisión de superficie preparada en modo solo lectura.",
            btn_script_txt="Ver Plan PNX",
            on_script=lambda: self.dock.seleccionar("pnx"),
            btn_chat_txt="Deck PNX",
            on_chat=lambda: self._abrir_deck_en_genesis("pnx"),
        )
        # 2. 450ms después: XentinelX detecta 3ra infracción y se posiciona encima de PNX
        self.after(450, lambda: self.toasts.mostrar(
            agente="XentinelX",
            titulo="STRIKE 3/3 · BLOQUEO CONDUCTUAL",
            mensaje="Incoherencia detectada en solicitud. Valida o apela en tu panel.",
            btn_script_txt="Apelar en XNX",
            on_script=lambda: self.dock.seleccionar("xnx"),
            btn_chat_txt="Deck XNX",
            on_chat=lambda: self._abrir_deck_en_genesis("xnx"),
        ))
        # 3. 900ms después: CypherX detecta puerto abierto en deep web y salta HASTA ARRIBA
        self.after(900, lambda: self.toasts.mostrar(
            agente="CypherX",
            titulo="PUERTO CRÍTICO ABIERTO (.ONION)",
            mensaje="Enlace sellado automáticamente para evitar fuga de datos.",
            btn_script_txt="Contención CPX",
            on_script=lambda: self.dock.seleccionar("cpx"),
            btn_chat_txt="Deck CPX",
            on_chat=lambda: self._abrir_deck_en_genesis("cpx"),
        ))
