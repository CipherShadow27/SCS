"""PNX en la vista nueva: terminal, botones, plan guiado y "Explicar en chat" con resultados reales."""
import re
import subprocess
import threading
from pathlib import Path

import customtkinter as ctk

from core import sesion
from TrinityOX.pnx.core import pnx_health
from ui.widgets.dashboard.accion_tarjeta import hallazgos

CHASIS = Path(__file__).resolve().parents[1] / "bio_chassis"
PANEL = {"Acciones": (("Analizar sistema", "scs_pnx_analyze_system.sh"),
                      ("Higiene", "scs_pnx_cyber_hygiene.sh")),
         "Revisiones": (("Discos", "scs_pnx_disk_health.sh"),
                        ("Arranque", "scs_pnx_boot_doctor.sh")),
         "Root": (("SMART completo", None),)}


def _hijos(w):
    for h in w.winfo_children():
        yield h
        yield from _hijos(h)


class ControlPNX:
    def __init__(self, vista, dashboard):
        self.v, self.d = vista, dashboard
        self.pasos, self.paso, self.ultima, self.salida, self.historial = [], 0, None, "", []
        botones = {w.cget("text"): w for w in _hijos(vista) if isinstance(w, ctk.CTkButton)}
        botones["Confirmar hecho ✓"].configure(command=self.confirmar)
        botones["Explicar en chat"].configure(command=self.explicar)
        botones["Historial"].configure(command=self.ver_historial)
        botones["Limpiar terminal"].configure(command=lambda: self._texto(vista.term_box, ""))
        tabs = next(w for w in _hijos(vista) if isinstance(w, ctk.CTkTabview))
        for nombre, acciones in PANEL.items():
            pestana = tabs.tab(nombre)
            for hijo in pestana.winfo_children():
                hijo.destroy()
            permiso = "scripts.root" if nombre == "Root" else "modules.run"
            for titulo, script in acciones:
                ctk.CTkButton(pestana, text=f"● {titulo}", height=26, fg_color="#121620",
                              hover_color="#1c222d",
                              state="normal" if sesion.tiene_permiso(permiso) else "disabled",
                              command=lambda t=titulo, s=script: self.ejecutar(t, s)
                              ).pack(fill="x", padx=12, pady=4)
        self._texto(vista.term_box, "PrimeNodeX listo. Elige una acción en el panel.\n")
        self._texto(vista.plan_box, "Sin revisión todavía. Ejecuta una acción.")

    def _texto(self, caja, texto, agregar=False):
        caja.configure(state="normal")
        if not agregar:
            caja.delete("1.0", "end")
        caja.insert("end", texto)
        caja.see("end")
        caja.configure(state="disabled")

    def ejecutar(self, titulo, script):
        permiso = "modules.run" if script else "scripts.root"
        if self.d._accion_en_curso or not sesion.tiene_permiso(permiso):
            return
        cmd = ["bash", str(CHASIS / script)] if script else pnx_health.smart_full_command_todos()
        if not cmd:
            return self._texto(self.v.term_box, "[!!] SMART completo necesita pkexec y smartctl.\n")
        self.ultima = (titulo, script)
        self.d._accion_en_curso = True
        self.d._ojo("ESCANEO")
        self._texto(self.v.term_box, f"> {titulo}\n")
        resultado = []

        def correr():
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, errors="replace",
                                   stdin=subprocess.DEVNULL, timeout=180)
                salida = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr)
                avisos = hallazgos("pnx", r.returncode, salida, titulo)
                if r.returncode in (2, *range(20, 26)) and not avisos:
                    salida += f"\n[..] NO VALIDADO (código {r.returncode}): no cuenta como fallo.\n"
                resultado.append((salida, avisos))
            except Exception as error:
                resultado.append(("", [f"No se pudo ejecutar: {error}"]))

        def esperar():
            if not resultado:
                return self.v.after(200, esperar)
            self.salida, avisos = resultado[0]
            self.historial.append(f"{titulo}: {'en orden' if not avisos else f'{len(avisos)} por revisar'}")
            self._texto(self.v.term_box, self.salida, agregar=True)
            self.d._accion_en_curso = False
            self.plan(avisos)
            self.d._terminar_accion(not avisos, avisos[:8])

        threading.Thread(target=correr, daemon=True).start()
        self.v.after(200, esperar)

    def plan(self, avisos):
        self.pasos, self.paso = list(avisos[:8]), 0
        self._pintar_plan()

    def _pintar_plan(self):
        if self.pasos:
            texto = f"▶ PASO {self.paso + 1} de {len(self.pasos)}\n{self.pasos[self.paso]}"
        else:
            texto = "En orden: sin hallazgos en la última revisión."
        self._texto(self.v.plan_box, texto)

    def confirmar(self):
        if not self.pasos or self.d._accion_en_curso:
            return
        if self.paso + 1 < len(self.pasos):
            self.paso += 1
            return self._pintar_plan()
        if self.ultima:  # no se da por resuelto sin volver a revisar
            self.v.chat_deck._burbuja("Pasos confirmados. Vuelvo a revisar para verificar.", "ia")
            return self.ejecutar(*self.ultima)
        self.plan([])  # plan recibido desde Génesis, ya confirmado
        self.d._avisos_pnx = []
        self.d._terminar_accion(True, [])

    def explicar(self):
        if self.pasos:
            texto = f"Paso {self.paso + 1} de {len(self.pasos)}. Esto reportó la revisión:\n{self.pasos[self.paso]}"
        elif self.salida:
            texto = "La última revisión quedó en orden:\n" + "\n".join(self.salida.strip().splitlines()[-4:])
        else:
            texto = "Todavía no hay una revisión. Ejecuta una acción y te explico el resultado."
        self.v.chat_deck._burbuja(texto, "ia")

    def ver_historial(self):
        self._texto(self.v.term_box, "\n".join(self.historial) or "Sin ejecuciones en esta sesión.")
