"""
============================================================
BIGSHADOW LABS | CerberOX
------------------------------------------------------------
Module:  CerberOX Engine
Version: 0.2.5-beta
------------------------------------------------------------
@Author:  CypherWolf
@Module:  tactical_dock,py
@Description:   Dock lateral colapsable conectado a 
                            métricas reales y turnos de TrinityOX.
============================================================
"""
import tkinter as tk
import customtkinter as ctk
from ui.widgets.dashboard.avisos import icono_pnx
from ui.widgets.dashboard.telemetria_ui_scs import MiniSparkline, NetPacketBus


class CollapsibleTacticalDock(ctk.CTkFrame):

    MODULOS = [
        ("genesis", "GÉNESIS", "GEN", "#e2e8f0"),
        ("pnx", "PrimeNodeX", "PNX", "#00ff66"),
        ("xnx", "XentinelX", "XNX", "#a855f7"),
        ("cpx", "CypherX", "CPX", "#ff2a2a"),
        ("extras", "KERNEL", "KRN", "#38bdf8"),
    ]

    TURNOS_UI = {
        "PrimeNodeX": {
            "color": "#00ff66",
            "dock_1": "ROOT // ZONAS",
            "dock_2": "PULSO // HARDWARE",
            "dock_3": "TÚNEL",
        },
        "XentinelX": {
            "color": "#a855f7",
            "dock_1": "RED // SECTORES",
            "dock_2": "LATIDO // INTRUSOS",
            "dock_3": "SEÑAL",
        },
        "CypherX": {
            "color": "#ff2a2a",
            "dock_1": "CMD // VECTORES",
            "dock_2": "SYS // CARGA_CRÍTICA",
            "dock_3": "UPLINK",
        },
    }

    def __init__(self, master, expanded_w=215, collapsed_w=56, turno="PrimeNodeX",
                 on_select=None, on_exit=None, **kwargs):
        super().__init__(
            master,
            width=expanded_w,
            fg_color="#090b0f",
            corner_radius=12,
            border_width=1,
            border_color="#1a1f29",
            **kwargs,
        )
        self.pack_propagate(False)
        self.expanded_w = expanded_w
        self.collapsed_w = collapsed_w
        self.current_w = expanded_w
        self.colapsado = False
        self._animating = False
        self._running = True
        self.on_select = on_select
        self.on_exit = on_exit
        self.activo = "genesis"
        self.accent = "#00ff66"
        self._iface_name = "wlan0"

        # 1. Cabecera superior
        self.top_bar = ctk.CTkFrame(self, fg_color="#0e1118", height=32, corner_radius=8)
        self.top_bar.pack(fill="x", padx=6, pady=(8, 4))
        self.top_bar.pack_propagate(False)

        self.header_lbl = ctk.CTkLabel(
            self.top_bar,
            text="ROOT // ZONAS",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#94a3b8",
        )
        self.header_lbl.pack(side="left", padx=(10, 0))

        self.toggle_btn = ctk.CTkButton(
            self.top_bar,
            text="◀",
            width=26,
            height=22,
            corner_radius=5,
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            fg_color="#151a24",
            hover_color="#1f2736",
            text_color=self.accent,
            command=self.toggle_dock,
        )
        self.toggle_btn.pack(side="right", padx=4)

        self.scan_cv = tk.Canvas(self, height=2, bg="#090b0f", highlightthickness=0)
        self.scan_cv.pack(fill="x", padx=8, pady=(0, 6))
        self._scan_pos = 0

        # 2. Botón SALIR fijo al fondo del dock
        self.exit_btn = ctk.CTkButton(
            self,
            text="⏼ )SALIR",
            height=32,
            corner_radius=8,
            font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
            fg_color="#dc2626",
            hover_color="#b91c1c",
            text_color="#ffffff",
            command=self.on_exit,
        )
        self.exit_btn.pack(side="bottom", fill="x", padx=10, pady=(4, 10))

        # 3. Vista Expandida
        self.full_view = ctk.CTkFrame(self, fg_color="transparent")
        self.full_view.pack(fill="both", expand=True)

        self.botones_full = {}
        for key, full_label, short_label, col in self.MODULOS:
            btn = ctk.CTkButton(
                self.full_view,
                text=f"  {full_label}",
                height=29,
                corner_radius=6,
                font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
                fg_color="#0e1117",
                hover_color="#161b24",
                border_width=1,
                border_color="#1c222d",
                text_color="#cbd5e1",
                anchor="w",
                command=lambda k=key: self.seleccionar(k),
            )
            btn.pack(fill="x", padx=10, pady=2)
            self.botones_full[key] = (btn, full_label, short_label, col)

        self.sector_lbl = ctk.CTkLabel(
            self.full_view,
            text="[SECTOR: GEN]",
            font=ctk.CTkFont(family="JetBrains Mono", size=9),
            text_color="#64748b",
        )
        self.sector_lbl.pack(pady=(4, 5))

        # Hardware Box
        hw_box = ctk.CTkFrame(self.full_view, fg_color="#0c0f14", corner_radius=8, border_width=1, border_color="#191e28")
        hw_box.pack(fill="x", padx=10, pady=4)

        self.hw_title_lbl = ctk.CTkLabel(
            hw_box, text="PULSO // HARDWARE",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#64748b", anchor="w"
        )
        self.hw_title_lbl.pack(fill="x", padx=10, pady=(6, 2))

        self.cpu_lbl = ctk.CTkLabel(
            hw_box, text="CPU: 0%", font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color="#e2e8f0", anchor="w"
        )
        self.cpu_lbl.pack(fill="x", padx=10)
        self.cpu_spark = MiniSparkline(hw_box, width=170, height=16, color=self.accent)
        self.cpu_spark.pack(padx=10, pady=(2, 4))

        self.ram_lbl = ctk.CTkLabel(
            hw_box, text="RAM: 0.0 / 0.0 GB", font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color="#e2e8f0", anchor="w"
        )
        self.ram_lbl.pack(fill="x", padx=10)
        self.ram_spark = MiniSparkline(hw_box, width=170, height=16, color=self.accent)
        self.ram_spark.pack(padx=10, pady=(2, 6))

        # Red Box
        net_box = ctk.CTkFrame(self.full_view, fg_color="#0c0f14", corner_radius=8, border_width=1, border_color="#191e28")
        net_box.pack(fill="x", padx=10, pady=4)

        self.net_title_lbl = ctk.CTkLabel(
            net_box, text="TÚNEL // wlan0",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#64748b", anchor="w"
        )
        self.net_title_lbl.pack(fill="x", padx=10, pady=(6, 2))

        self.surface_lbl = ctk.CTkLabel(
            net_box, text="RED [VPN INACTIVA]",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#94a3b8", anchor="w"
        )
        self.surface_lbl.pack(fill="x", padx=10, pady=(0, 2))

        self.rx_lbl = ctk.CTkLabel(
            net_box, text="● Rx ↓ 0.00 KiBps", font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color="#00ff66", anchor="w"
        )
        self.rx_lbl.pack(fill="x", padx=10)

        self.tx_lbl = ctk.CTkLabel(
            net_box, text="● Tx ↑ 0.00 KiBps", font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color="#64748b", anchor="w"
        )
        self.tx_lbl.pack(fill="x", padx=10, pady=(0, 2))

        self.net_bus = NetPacketBus(net_box, width=170, height=20, rx_color=self.accent, tx_color="#38bdf8")
        self.net_bus.pack(padx=10, pady=(2, 6))

        # 4. Vista Colapsada (Siglas)
        self.mini_view = ctk.CTkFrame(self, fg_color="transparent")
        self.botones_mini = {}

        for key, _, short_lbl, col in self.MODULOS:
            btn = ctk.CTkButton(
                self.mini_view,
                text=short_lbl,
                width=40,
                height=29,
                corner_radius=6,
                font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
                fg_color="#0e1117",
                hover_color="#161b24",
                border_width=1,
                border_color="#1c222d",
                text_color="#94a3b8",
                command=lambda k=key: self.seleccionar(k),
            )
            btn.pack(pady=2)
            self.botones_mini[key] = (btn, short_lbl, col)

        ctk.CTkFrame(self.mini_view, height=1, width=32, fg_color="#1a1f29").pack(pady=8)
        self.mini_hw_cv = tk.Canvas(self.mini_view, width=36, height=58, bg="#090b0f", highlightthickness=0)
        self.mini_hw_cv.pack(pady=4)

        self.mini_net_led = ctk.CTkLabel(
            self.mini_view,
            text="●\nNET",
            font=ctk.CTkFont(family="JetBrains Mono", size=8, weight="bold"),
            text_color="#00ff66",
        )
        self.mini_net_led.pack(side="bottom", pady=6)

        self.set_turno(turno)
        self.seleccionar("genesis")
        self._animar_scanner()

    def set_turno(self, ia_turno: str):
        """Actualiza cabeceras y colores de acento según la IA de guardia."""
        cfg = self.TURNOS_UI.get(ia_turno, self.TURNOS_UI["PrimeNodeX"])
        self.accent = cfg["color"]
        self.header_lbl.configure(text=cfg["dock_1"])
        self.hw_title_lbl.configure(text=cfg["dock_2"])
        self._net_prefix = cfg["dock_3"]
        self.net_title_lbl.configure(text=f"{self._net_prefix} // {self._iface_name}")
        self.toggle_btn.configure(text_color=self.accent)

    def update_metrics(self, cpu_pct: float, ram_used_gb: float, ram_total_gb: float,
                       rx_kbps: float, tx_kbps: float, iface: str = "wlan0",
                       surface_text: str = "", surface_color: str = "#94a3b8"):
        """Método público para alimentar el dock desde el loop real de psutil."""
        if not self.winfo_exists():
            return

        if iface != self._iface_name:
            self._iface_name = iface
            self.net_title_lbl.configure(text=f"{getattr(self, '_net_prefix', 'TÚNEL')} // {iface}")

        ram_pct = (ram_used_gb / ram_total_gb * 100.0) if ram_total_gb > 0 else 0.0

        self.cpu_lbl.configure(text=f"CPU: {int(cpu_pct)}%")
        self.cpu_spark.push_valor(cpu_pct, color=self.accent)

        self.ram_lbl.configure(text=f"RAM: {ram_used_gb:.1f} / {ram_total_gb:.1f} GB")
        self.ram_spark.push_valor(ram_pct, color=self.accent)

        if surface_text:
            self.surface_lbl.configure(text=surface_text, text_color=surface_color)

        self.rx_lbl.configure(text=f"● Rx ↓ {rx_kbps:.2f} KiBps", text_color=self.accent if rx_kbps > 0.2 else "#475569")
        self.tx_lbl.configure(text=f"● Tx ↑ {tx_kbps:.2f} KiBps", text_color="#38bdf8" if tx_kbps > 0.2 else "#475569")
        self.net_bus.set_traffic(rx_kbps, tx_kbps, rx_color=self.accent)

        # Mini vúmetros de vista colapsada
        self.mini_hw_cv.delete("all")
        self.mini_hw_cv.create_rectangle(6, 4, 15, 44, fill="#11151e", outline="#1e2430")
        h_cpu = int((min(100.0, cpu_pct) / 100.0) * 38)
        self.mini_hw_cv.create_rectangle(7, 43 - h_cpu, 14, 43, fill=self.accent, outline="")
        self.mini_hw_cv.create_text(10, 52, text="C", fill="#64748b", font=("JetBrains Mono", 7, "bold"))

        self.mini_hw_cv.create_rectangle(21, 4, 30, 44, fill="#11151e", outline="#1e2430")
        h_ram = int((min(100.0, ram_pct) / 100.0) * 38)
        self.mini_hw_cv.create_rectangle(22, 43 - h_ram, 29, 43, fill="#38bdf8", outline="")
        self.mini_hw_cv.create_text(25, 52, text="R", fill="#64748b", font=("JetBrains Mono", 7, "bold"))

        self.mini_net_led.configure(text_color=self.accent if (rx_kbps + tx_kbps) > 0.5 else "#475569")

    _asistencia = ()
    _asistencia_en_pantalla = True

    def mostrar_asistencia(self, comando):
        """Acceso al plan guiado de PNX, con la misma estética que el resto del dock."""
        self.ocultar_asistencia()
        estilo = dict(height=29, corner_radius=6, fg_color="#0e1117", hover_color="#161b24",
                      border_width=1, border_color="#1c222d", text_color="#00ff66",
                      command=comando,
                      font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"))
        largo = ctk.CTkButton(self.full_view, text="  Asistencia PNX", anchor="w", **estilo)
        icono = icono_pnx(22)
        corto = ctk.CTkButton(self.mini_view, text="" if icono else "PNX", image=icono, width=40, **estilo)
        self._asistencia = (largo, corto)
        self.ver_asistencia(self._asistencia_en_pantalla)

    def ver_asistencia(self, visible: bool):
        """Solo Génesis y KERNEL la muestran."""
        self._asistencia_en_pantalla = visible
        if not self._asistencia:
            return
        largo, corto = self._asistencia
        if visible:
            largo.pack(fill="x", padx=10, pady=2, after=self.net_bus.master)
            corto.pack(pady=2, after=self.mini_hw_cv)
        else:
            largo.pack_forget()
            corto.pack_forget()

    def ocultar_asistencia(self):
        for boton in self._asistencia:
            boton.destroy()
        self._asistencia = ()

    def toggle_dock(self):
        if self._animating:
            return
        self._animating = True
        self.colapsado = not self.colapsado

        if self.colapsado:
            self.full_view.pack_forget()
            self.header_lbl.pack_forget()
            self.toggle_btn.pack_forget()
            self.toggle_btn.configure(text="▶")
            self.toggle_btn.pack(expand=True)
            self.exit_btn.configure(text="⏻")
            self.exit_btn.pack_configure(padx=8)
            self._animar_ancho(self.collapsed_w, mostrar_mini=True)
        else:
            self.mini_view.pack_forget()
            self.toggle_btn.pack_forget()
            self.header_lbl.pack(side="left", padx=(10, 0))
            self.toggle_btn.configure(text="◀")
            self.toggle_btn.pack(side="right", padx=4)
            self.exit_btn.configure(text="⏻ SALIR")
            self.exit_btn.pack_configure(padx=10)
            self._animar_ancho(self.expanded_w, mostrar_mini=False)

    def _animar_ancho(self, target_w: int, mostrar_mini: bool):
        if not self.winfo_exists():
            return
        diff = target_w - self.current_w
        if abs(diff) <= 18:
            self.current_w = target_w
            self.configure(width=target_w)
            if mostrar_mini:
                self.mini_view.pack(fill="both", expand=True)
            else:
                self.full_view.pack(fill="both", expand=True)
            self._animating = False
            return

        step = 18 if diff > 0 else -18
        self.current_w += step
        self.configure(width=self.current_w)
        self.after(14, lambda: self._animar_ancho(target_w, mostrar_mini))

    def seleccionar(self, key: str):
        self.activo = key
        for k, (btn, full_label, short_label, col) in self.botones_full.items():
            if k == key:
                btn.configure(text=f"▶ {full_label}", border_color=col, text_color=col, fg_color="#131822")
                self.sector_lbl.configure(text=f"[SECTOR: {short_label}]", text_color=col)
            else:
                btn.configure(text=f"  {full_label}", border_color="#1c222d", text_color="#94a3b8", fg_color="#0e1117")

        for k, (btn, short_lbl, col) in self.botones_mini.items():
            if k == key:
                btn.configure(border_color=col, text_color=col, fg_color="#131822")
            else:
                btn.configure(border_color="#1c222d", text_color="#94a3b8", fg_color="#0e1117")

        if self.on_select:
            self.on_select(key)

    def _animar_scanner(self):
        if not self._running or not self.winfo_exists():
            return
        w = self.scan_cv.winfo_width()
        if w > 10:
            self.scan_cv.delete("all")
            self._scan_pos = (self._scan_pos + 4) % w
            self.scan_cv.create_line(self._scan_pos, 1, min(w, self._scan_pos + 24), 1, fill=self.accent, width=2)
        self.after(55, self._animar_scanner)

    def stop(self):
        self._running = False
        self.net_bus.stop()
