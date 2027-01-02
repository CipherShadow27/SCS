"""KERNEL · HARDWARE: datos del equipo arriba y registros por categoría abajo, según el rol."""
import threading
from pathlib import Path

import customtkinter as ctk

from core import sesion
from core.kernel import kernel_salud
from . import sistema

RAIZ = Path(__file__).resolve().parents[3]
REGISTROS = ("todas", "accesos", "errores", "scripts", "seguridad", "sistema", "roles", "historial")


class Hardware:
    def _build_hardware(self):
        f = ctk.CTkFrame(self.content_area, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        fuente = ctk.CTkFont(family="JetBrains Mono", size=10)
        estilo = dict(fg_color="#06080c", text_color="#cbd5e1", font=fuente)
        equipo = ctk.CTkTextbox(f, height=150, **estilo)
        equipo.pack(fill="x", padx=16, pady=(14, 8))
        selector = ctk.CTkSegmentedButton(f, values=[r.capitalize() for r in REGISTROS], font=fuente,
                                          command=lambda v: self._ver_registro(v.lower()))
        selector.pack(fill="x", padx=16, pady=(0, 8))
        selector.set("Todas")
        self.log_box = ctk.CTkTextbox(f, **estilo)
        self.log_box.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        detalle = sesion.tiene_permiso("hardware.detail")

        def datos():
            d = sistema.datos_sistema(RAIZ)
            claves = ["interfaz", "uptime", "kernel", "disco", "ram", "ufw", "actualizaciones"]
            if detalle:
                d["gateway"] = sistema.enmascarar_ip(d["gateway"])
                d["ip_publica"] = sistema.enmascarar_ip(d["ip_publica"])
                claves += ["gateway", "ip_publica", "puertos", "servicios_fallidos"]
            return "\n".join(f"{c.replace('_', ' ').upper()}: {d[c]}" for c in claves)

        self._leer_en_hilo(equipo, datos)
        self._ver_registro("todas")
        return f

    def _ver_registro(self, categoria):
        # el rol decide el alcance: todo, solo lo propio o nada
        alcance = sesion.alcance_permiso("audit.view")
        usuario = sesion.usuario()
        self._categoria = categoria

        def leer():
            if not sesion.tiene_permiso("audit.view"):
                return "Registros: tu rol no permite verlos."
            return kernel_salud.estado_logger(RAIZ, "debug", False, 200, categoria=categoria,
                                              usuario=usuario, alcance=alcance)["texto"] or "Sin eventos."

        self._leer_en_hilo(self.log_box, leer, lambda: self._categoria == categoria)

    def _leer_en_hilo(self, caja, leer, vigente=lambda: True):
        salida = []

        def poner(texto):
            caja.configure(state="normal")
            caja.delete("1.0", "end")
            caja.insert("end", texto)
            caja.configure(state="disabled")

        def correr():
            try:
                salida.append(leer())
            except Exception as error:
                salida.append(f"NO VALIDADO: {error}")

        def esperar():
            if not salida:
                return self.after(200, esperar)
            if vigente():
                poner(salida[0])

        poner("Leyendo…")
        threading.Thread(target=correr, daemon=True).start()
        self.after(200, esperar)
