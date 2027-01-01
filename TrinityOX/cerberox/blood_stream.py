"""
============================================================
BIGSHADOW LABS | CerberOX
------------------------------------------------------------
Module:  CerberOX Engine
Version: 0.1.0-beta
------------------------------------------------------------
@Author:  CypherWolf
@Module:     blood_stream.py
@Description: Nunca se cansa de cazar es como si siempre 
tuviera hambre.por lo que su  flujo de datos  y al 
streaming lo mantiene en constante de telemetria
============================================================
"""

import customtkinter as ctk
import time
import sys
from pathlib import Path

SUBSYSTEM_ROOT = Path(__file__).resolve().parent
if str(SUBSYSTEM_ROOT) not in sys.path:
    sys.path.insert(0, str(SUBSYSTEM_ROOT))
    
from TrinityOX.cerberox.core.ui.enters.scs_turns import PALETA, get_shift_info
from TrinityOX.cerberox.core.ui.widgets.crimson_optic import CerberusDaemon
from TrinityOX.cerberox.logic.net_watcher import NetworkWatcher

class k3rbeye(ctk.CTk):
    """Subsistema visual CerberOX con retorno automático a REPOSO por turno."""

    TEMP_DURATION_MS = 5000

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("CerberOX // Subsistema Holográfico v3")
        self.geometry("680x810")
        self.configure(fg_color="#000000")
        self._reset_job = None

        shift_frame = ctk.CTkFrame(self, fg_color="#0C0D12", corner_radius=8)
        shift_frame.pack(pady=(10, 2), padx=16, fill="x")

        ctk.CTkLabel(
            shift_frame, text="TURNO:", font=("Consolas", 11, "bold"), text_color="#94A3B8"
        ).pack(side="left", padx=(10, 6), pady=6)

        shift_buttons = [
            ("AUTO (RELOJ)", None, "#00F0FF"),
            ("MAÑANA (PNX)", "MANANA", PALETA["pnx"]["activo"]),
            ("TARDE (XNX)", "TARDE", PALETA["xnx"]["activo"]),
            ("NOCHE (CPX)", "NOCHE", PALETA["cpx"]["activo"]),
        ]
        for label, shift_val, col in shift_buttons:
            ctk.CTkButton(
                shift_frame, text=label, width=115, height=26, fg_color="#111111",
                border_color=col, border_width=1, hover_color=col, text_color="#E8E8E8",
                font=("Consolas", 10, "bold"),
                command=lambda sv=shift_val: self.select_shift(sv)
            ).pack(side="left", padx=4, pady=6)

        self.core = CerberusDaemon(self, size=540, bg="#000000")
        self.core.pack(pady=(6, 4))

        self.status_label = ctk.CTkLabel(
            self, text="", font=("Consolas", 13, "bold"), text_color="#00e5ff"
        )
        self.status_label.pack(pady=(0, 6))

        btn_grid = ctk.CTkFrame(self, fg_color="transparent")
        btn_grid.pack(pady=4)

        buttons = [
            ("DESCONEXION", "#00e5ff"),
            ("ESCANEO", "#00ff88"),
            ("ALERTA", "#ff1744"),
            ("CUARENTENA", "#ffd60a"),
            ("TOR", "#ff2a2a"),
            ("VPN", "#ffee00"),
            ("TOR/VPN", "#ff9e00"),
            ("CARGA", "#ff8800"),
            ("GLITCH", "#ff0055"),
        ]
        for i, (mode, color) in enumerate(buttons):
            r, c = divmod(i, 3)
            ctk.CTkButton(
                btn_grid, text=mode, width=140, fg_color="#111111",
                border_color=color, border_width=2, hover_color=color,
                command=lambda m=mode, col=color: self.trigger_temp_mode(m, col)
            ).grid(row=r, column=c, padx=6, pady=4)

        self.return_to_reposo()
        self.watcher = NetworkWatcher(on_transition=self._on_network_event)
        self.watcher.start()

    def _on_network_event(self, mode: str, color: str):
        self.after(0, lambda: self.trigger_temp_mode(mode, color))

    def select_shift(self, shift_val: str | None):
        self.core.set_forced_shift(shift_val)
        if self.core.mode == "REPOSO":
            self.return_to_reposo()

    def trigger_temp_mode(self, mode: str, color: str):
        if self._reset_job is not None:
            self.after_cancel(self._reset_job)

        self.core.set_mode(mode)
        secs = self.TEMP_DURATION_MS // 1000
        self.status_label.configure(
            text=f"CERBEROX // {mode} (retorno a REPOSO en {secs}s)",
            text_color=color
        )
        if mode != "ALERTA":
            self._reset_job = self.after(self.TEMP_DURATION_MS, self.return_to_reposo)

    def return_to_reposo(self):
        self._reset_job = None
        self.core.set_mode("REPOSO")
        turno, agente, col = get_shift_info(self.core.forced_shift)
        self.status_label.configure(
            text=f"CERBEROX // REPOSO [{turno} • {agente}]",
            text_color=col
        )

    def destroy(self):
        if hasattr(self, "watcher"):
            self.watcher.stop()
        super().destroy()

if __name__ == "__main__":
    app = k3rbeye()
    app.mainloop()
