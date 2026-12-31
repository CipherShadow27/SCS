"""
============================================================
BIGSHADOW LABS | CerberOX
------------------------------------------------------------
Module:  CerberOX Engine
Version: 0.1.0-beta
------------------------------------------------------------
@Author:  CypherWolf
@Module:   hud_cerberox.py
@Description: Contenedor embebible para el bloque inferior 
derecho de TrinityOX. Combina el registro rápido de 
eventos/arbitraje (izquierda) y el núcleo holográfico 
CerberusDaemon escalado (derecha).
============================================================
"""
import datetime
import sys
from pathlib import Path


# Añade la carpeta raíz 'cerberox' al sys.path automáticamente
ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ui_cerberox.dashboard_cerberox.terminal_tnx import TerminalEnVivo
from ui_cerberox.enters_cerberox.scs_turns import NEUTROS, get_shift_info
from ui_cerberox.widgets_cerberox.crimson_optic import CerberusDaemon
from engine_cerberox.logic_cerberox.net_watcher import NetworkWatcher

import customtkinter as ctk

try:
    from ui_cerberox.effects_cerberox.veil_decrypt import GlitchVeiLoop
except Exception:
    GlitchVeiLoop = None

class CerberusPanel(ctk.CTkFrame):
    """Contenedor compacto unificado con TerminalEnVivo, Audio Táctico y Holograma CerberOX."""

    TEMP_DURATION_MS = 5000
    EVENTOS_TERMINAL = {
        "VPN", "TOR", "TOR/VPN", "DESCONEXION",
        "ALERTA", "CUARENTENA", "GLITCH", "ESCANEO"
    }
    SOUND_MAP = {
        "VPN": "lock",
        "TOR": "lock",
        "TOR/VPN": "lock",
        "ESCANEO": "lock",
        "DESCONEXION": "glitch",
        "GLITCH": "glitch",
        "ALERTA": "alert",
        "CUARENTENA": "alert",
    }

    def __init__(
        self,
        master,
        core_size: int = 235,
        enable_watcher: bool = True,
        enable_sfx: bool = True,
        on_forward_event=None,
        **kwargs,
    ):
        super().__init__(
            master,
            height=265,
            fg_color="#0B0B10",
            corner_radius=10,
            border_width=1,
            border_color="#2E3244",
            **kwargs,
        )
        self._reset_job = None
        self.watcher = None
        self.on_forward_event = on_forward_event
        self.sfx = GlitchVeiLoop(habilitado=enable_sfx, volumen=0.22) if GlitchVeiLoop else None

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(0, weight=1)

        # --- Izquierda: TerminalEnVivo unificada ---
        self.terminal = TerminalEnVivo(self, width=380, height=248)
        self.terminal.grid(row=0, column=0, padx=(8, 4), pady=8, sticky="nsew")

        # --- Derecha: Núcleo Holográfico fundido con #0B0B10 ---
        right_box = ctk.CTkFrame(self, fg_color="#0B0B10")
        right_box.grid(row=0, column=1, padx=(4, 10), pady=6, sticky="ns")

        self.core = CerberusDaemon(right_box, size=core_size, bg="#0B0B10")
        self.core.pack(pady=(2, 0))

        bottom_bar = ctk.CTkFrame(right_box, fg_color="transparent")
        bottom_bar.pack(fill="x", pady=(0, 2))

        self.status_label = ctk.CTkLabel(
            bottom_bar,
            text="",
            font=("Consolas", 10, "bold"),
            text_color=NEUTROS["cian_cerberus"],
        )
        self.status_label.pack(side="left", padx=4)

        ctk.CTkButton(
            bottom_bar,
            text="REARMAR",
            width=56,
            height=18,
            fg_color="#12121A",
            border_width=1,
            border_color="#2E3244",
            hover_color="#1F2230",
            text_color="#94A3B8",
            font=("Consolas", 8, "bold"),
            command=self.return_to_reposo,
        ).pack(side="right", padx=(2, 4))

        self.btn_sfx = ctk.CTkButton(
            bottom_bar,
            text="SFX" if (self.sfx and self.sfx.habilitado) else "MUTE",
            width=38,
            height=18,
            fg_color="#12121A",
            border_width=1,
            border_color="#2E3244",
            hover_color="#1F2230",
            text_color="#00F0FF" if (self.sfx and self.sfx.habilitado) else "#64748B",
            font=("Consolas", 8, "bold"),
            command=self.toggle_sfx,
        )
        self.btn_sfx.pack(side="right", padx=2)

        self.terminal.enlazar_cerberus(self)
        self.terminal.insertar_inmediato("CerberOX", "Núcleo táctico en línea.")
        self.return_to_reposo(silent=True)

        if enable_watcher:
            self.watcher = NetworkWatcher(on_transition=self._on_network_event)
            self.watcher.start()

    def toggle_sfx(self):
        if not self.sfx:
            return
        self.sfx.habilitado = not self.sfx.habilitado
        activo = self.sfx.habilitado
        self.btn_sfx.configure(
            text="SFX" if activo else "MUTE",
            text_color="#00F0FF" if activo else "#64748B",
        )

    def _on_network_event(self, mode: str, color: str):
        self.after(0, lambda: self.set_system_state(mode, color, source="NET_WATCHER"))

    def set_system_state(self, mode: str, color: str, source: str = "CORE"):
        if self._reset_job is not None:
            self.after_cancel(self._reset_job)
            self._reset_job = None

        self.core.set_mode(mode)
        msg = f"[{source}] Estado -> {mode}"

        if self.sfx and mode in self.SOUND_MAP:
            self.sfx.play(self.SOUND_MAP[mode])

        if callable(self.on_forward_event):
            try:
                self.on_forward_event(
                    mode=mode,
                    mensaje=msg,
                    critico=(mode in self.EVENTOS_TERMINAL),
                )
            except Exception:
                pass

        if mode == "ALERTA":
            self.status_label.configure(text="CERBEROX // ALERTA CRÍTICA", text_color=color)
        else:
            secs = self.TEMP_DURATION_MS // 1000
            self.status_label.configure(text=f"{mode} ({secs}s)", text_color=color)
            self._reset_job = self.after(self.TEMP_DURATION_MS, self.return_to_reposo)

    def return_to_reposo(self, silent: bool = False):
        if self._reset_job is not None:
            self.after_cancel(self._reset_job)
            self._reset_job = None

        self.core.set_mode("REPOSO")
        turno, agente, col = get_shift_info(self.core.forced_shift)
        self.status_label.configure(text=f"REPOSO // {agente}", text_color=col)
        if self.sfx and not silent:
            self.sfx.play("servo")

    def shutdown(self):
        if self.watcher is not None:
            self.watcher.stop()
        self.core.running = False

if __name__ == "__main__":
    import sys
    from pathlib import Path

    root_dir = Path(__file__).resolve().parents[3]
    if str(root_dir) not in sys.path:
        sys.path.insert(0, str(root_dir))

    ctk.set_appearance_mode("dark")
    demo = ctk.CTk()
    demo.title("Preview // CerberOX HUD Unificado")
    demo.geometry("760x285")
    demo.configure(fg_color="#070709")

    panel = CerberusPanel(demo, core_size=235)
    panel.pack(fill="both", expand=True, padx=10, pady=10)

    demo.protocol("WM_DELETE_WINDOW", lambda: (panel.shutdown(), demo.destroy()))
    demo.mainloop()