"""PNX en la vista nueva: terminal, botones, plan guiado y "Explicar en chat" con resultados reales."""
import re
import shutil
import subprocess
import threading
from pathlib import Path

import customtkinter as ctk

from core import sesion
from TrinityOX.pnx.ui.elevacion import con_permiso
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

    def ejecutar(self, titulo, script, verificando=False):
        permiso = "modules.run" if script else "scripts.root"
        if self.d._accion_en_curso or not sesion.tiene_permiso(permiso):
            return
        self.ultima = (titulo, script)
        self.d._accion_en_curso = True
        self.d._ojo("ESCANEO")
        self._texto(self.v.term_box, f"> {titulo}\n")

        def lanzar(cmd, entrada=None):
            self._correr(titulo, cmd, entrada, verificando)

        if script:
            return lanzar(["bash", str(CHASIS / script)])
        bash, smartctl = shutil.which("bash"), shutil.which("smartctl")
        if not smartctl:
            return self._sin_permiso("Falta smartctl. Instala el paquete smartmontools.")
        con_permiso(self.v, [bash, str(CHASIS / "scs_pnx_disk_health.sh"), "smart"],
                    lanzar, self._sin_permiso)

    def _sin_permiso(self, motivo):
        """No se ejecutó: no es hallazgo ni fallo, y el plan no cambia."""
        self.d._accion_en_curso = False
        self.d._ojo("REPOSO", "MANANA" if self.pasos else None)
        self._texto(self.v.term_box, f"[..] NO VALIDADO: {motivo}\n", agregar=True)
        self.v.chat_deck._burbuja(f"No pude revisar: {motivo}", "ia")

    def _correr(self, titulo, cmd, entrada, verificando):
        resultado = []

        def correr():
            try:
                r = subprocess.run(cmd, input=entrada or "", capture_output=True, text=True,
                                   errors="replace", timeout=180)
                salida = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr)
                resultado.append((r.returncode, salida))
            except Exception as error:
                resultado.append((None, f"No se pudo ejecutar: {error}"))

        def esperar():
            if not resultado:
                return self.v.after(200, esperar)
            codigo, salida = resultado[0]
            # sudo o pkexec rechazaron: el script nunca corrió
            negado = (cmd[0].endswith("pkexec") and codigo in (126, 127)) or (
                cmd[0].endswith("sudo") and codigo == 1 and "SCS" not in salida)
            if negado:
                return self._sin_permiso(salida.strip().splitlines()[-1] if salida.strip() else "autorización rechazada.")
            if codigo is None:
                return self._sin_permiso(salida)
            avisos = hallazgos("pnx", codigo, salida, titulo)
            if codigo in (2, *range(20, 26)) and not avisos:
                salida += f"\n[..] NO VALIDADO (código {codigo}): no cuenta como fallo.\n"
            self.salida = salida
            self.historial.append(f"{titulo}: {'en orden' if not avisos else f'{len(avisos)} por revisar'}")
            self._texto(self.v.term_box, salida, agregar=True)
            self.d._accion_en_curso = False
            self.plan(avisos)
            if verificando:
                if avisos:
                    texto = f"Revisé de nuevo y quedan {len(avisos)} pendientes. Empecemos por:\n{avisos[0]}"
                elif codigo == 0:
                    texto = "Verificado: ya no hay hallazgos. Buen trabajo."
                else:
                    texto = f"Revisé de nuevo: no hay alertas, pero no pude validarlo todo (código {codigo})."
                self.v.chat_deck._burbuja(texto, "ia")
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
            self._pintar_plan()
            return self.v.chat_deck._burbuja(
                f"Paso {self.paso} confirmado. Sigue el paso {self.paso + 1}:\n{self.pasos[self.paso]}", "ia")
        if self.ultima:  # no se da por resuelto sin volver a revisar
            self.v.chat_deck._burbuja("Pasos confirmados. Vuelvo a revisar para verificar.", "ia")
            return self.ejecutar(*self.ultima, verificando=True)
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
