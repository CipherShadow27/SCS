"""Botones de las tarjetas de Génesis: resaltar, ejecutar en su sitio y avisar a Cerberox."""
import subprocess
import threading

from core.registro.scripts_fase1 import scripts_para
from ui.widgets.dashboard.avisos import icono_pnx

# Script de cada tarjeta (por nombre, dentro de la lista registrada de cada IA)
SCRIPT = {"pnx": "scs_pnx_analyze_system.sh", "cpx": "scs_cpx_guard.sh",
          "xnx": "scs_xnx_check_intrusions.sh"}
ALERTAS = ("[!!]", "FIN: ATENCIÓN", "FIN: ERROR")


def hallazgos(key, codigo, salida, titulo):
    """Líneas para el Plan Guiado. PNX sigue CONTRATO_PNX_BETA25 (códigos de salida)."""
    lineas = [l.strip() for l in salida.splitlines()]
    if key != "pnx":
        avisos = [l for l in lineas if any(a in l for a in ALERTAS)]
        return avisos or ([f"{titulo} terminó con código {codigo}."] if codigo else [])
    avisos = [l for l in lineas if "[!!]" in l or "FIN: ERROR" in l]
    if codigo == 10:  # hallazgo
        return [l for l in lineas if "[!]" in l or "[!!]" in l] or [f"{titulo}: hay un hallazgo por revisar."]
    if codigo not in (0, 2, *range(20, 26)) and not avisos:
        avisos = [f"{titulo} terminó con código {codigo}."]
    return avisos


def _ejecutar(key):
    """Devuelve (ok, líneas a revisar). Sin permiso o sin script no se ejecuta nada."""
    try:
        from core import sesion
        if not sesion.tiene_permiso("modules.run"):
            return False, ["Tu sesión no tiene permiso para ejecutar módulos."]
        ruta = next(s["ruta_resuelta"] for s in scripts_para(key) if s["nombre"] == SCRIPT[key])
        r = subprocess.run(["bash", str(ruta)], capture_output=True, text=True,
                           errors="replace", timeout=180)
        avisos = hallazgos(key, r.returncode, r.stdout + r.stderr, SCRIPT[key])
        if key == "pnx":
            from TrinityOX.pnx.core import memoria
            avisos = memoria.separar(avisos)[0]  # lo marcado por el operador no alarma
        return not avisos, avisos[:8]
    except Exception as error:
        return False, [f"No se pudo ejecutar: {error}"]


class AccionTarjetas:
    """Mixin del dashboard."""

    _accion_en_curso = False
    _avisos_pnx = ()
    _chat_asistencia = None

    def _accion_tarjeta_ia(self, key: str):
        if self._accion_en_curso:
            return
        self._accion_en_curso = True
        self._cambiar_pantalla("genesis")
        for k, tarjeta in self.cards_grid.cards.items():
            tarjeta["frame"].configure(border_width=2 if k == key else 1)
        self._ojo("ESCANEO")
        resultado = []
        threading.Thread(target=lambda: resultado.append(_ejecutar(key)), daemon=True).start()

        def esperar():
            if not resultado:
                self.after(200, esperar)
                return
            self._accion_en_curso = False
            self._terminar_accion(*resultado[0])
        self.after(200, esperar)

    def _ojo(self, modo, turno=None):
        """Estado fijo del núcleo de Cerberox (sin el regreso automático)."""
        panel = getattr(self, "cerberus", None)
        if panel is None:
            return
        panel.core.set_forced_shift(turno)
        if modo == "REPOSO":
            panel.return_to_reposo(silent=True)
            return
        panel.set_system_state(modo, "#00F0FF", source="GENESIS")
        if panel._reset_job is not None:
            panel.after_cancel(panel._reset_job)
            panel._reset_job = None
        panel.status_label.configure(text=f"{modo} // CARGANDO")

    def _terminar_accion(self, ok, avisos):
        self._ojo("REPOSO", "MANANA")  # turno PrimeNodeX
        if ok:
            self.dock.ocultar_asistencia()
            self.after(4000, lambda: None if self._accion_en_curso else self._ojo("REPOSO"))
        else:
            self._avisos_pnx = avisos
            self.dock.mostrar_asistencia(self._abrir_asistencia)

    def _abrir_asistencia(self):
        from ui.widgets.chat.chat_overlay import UnifiedFloatingDeck
        if self._chat_asistencia is None or not self._chat_asistencia.winfo_exists():
            self._chat_asistencia = UnifiedFloatingDeck(self, agente="PrimeNodeX", pnx_avatar_img=icono_pnx())
        self._chat_asistencia.abrir(side="left")
        pasos = "\n".join(f"{i}. {a}" for i, a in enumerate(self._avisos_pnx, 1))
        self._chat_asistencia.agregar_mensaje("PrimeNodeX", "Plan guiado, revisa en orden:\n" + pasos)
