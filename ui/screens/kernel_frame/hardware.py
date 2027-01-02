"""KERNEL · HARDWARE: datos del equipo arriba y registros por categoría abajo, según el rol."""
import shutil
import threading
from pathlib import Path

import customtkinter as ctk

from core import sesion
from core.kernel import kernel_salud
from . import sistema

RAIZ = Path(__file__).resolve().parents[3]
REGISTROS = ("todas", "accesos", "errores", "scripts", "seguridad", "sistema", "roles", "historial")


class Hardware:
    _turnos = {}
    def _build_hardware(self):
        f = ctk.CTkFrame(self.content_area, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        fuente = ctk.CTkFont(family="JetBrains Mono", size=10)
        estilo = dict(fg_color="#06080c", text_color="#cbd5e1", font=fuente)
        equipo = ctk.CTkTextbox(f, height=150, **estilo)
        equipo.pack(fill="x", padx=16, pady=(14, 8))
        detalle = sesion.tiene_permiso("hardware.detail")
        fila = ctk.CTkFrame(f, fg_color="transparent")
        fila.pack(fill="x", padx=16, pady=(0, 8))
        boton = dict(height=28, fg_color="#10141d", hover_color="#1a2130", border_width=1,
                     border_color="#1c222d", font=fuente)
        ctk.CTkButton(fila, text="Revelar IP / gateway (10 s)", text_color="#f87171",
                      state="normal" if detalle else "disabled",
                      command=lambda: self._revelar_ip(equipo, datos), **boton).pack(side="left", padx=(0, 8))
        ctk.CTkButton(fila, text="Borrar caché de SCS", text_color="#e2e8f0",
                      state="normal" if sesion.tiene_permiso("kernel.cleanup") else "disabled",
                      command=lambda: self._borrar_cache(aviso), **boton).pack(side="left")
        aviso = ctk.CTkLabel(fila, text="", font=fuente, text_color="#94a3b8")
        aviso.pack(side="left", padx=10)
        selector = ctk.CTkSegmentedButton(f, values=[r.capitalize() for r in REGISTROS], font=fuente,
                                          command=lambda v: self._ver_registro(v.lower()))
        selector.pack(fill="x", padx=16, pady=(0, 8))
        selector.set("Todas")
        self.log_box = ctk.CTkTextbox(f, **estilo)
        self.log_box.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        def datos(revelar=False):
            d = sistema.datos_sistema(RAIZ)
            claves = ["interfaz", "uptime", "kernel", "disco", "ram", "ufw", "actualizaciones"]
            if detalle:
                if not revelar:
                    d["gateway"] = sistema.enmascarar_ip(d["gateway"])
                    d["ip_publica"] = sistema.enmascarar_ip(d["ip_publica"])
                claves += ["gateway", "ip_publica", "puertos", "servicios_fallidos"]
            return "\n".join(f"{c.replace('_', ' ').upper()}: {d[c]}" for c in claves)

        self._leer_en_hilo(equipo, datos)
        self._ver_registro("todas")
        return f

    def _revelar_ip(self, caja, datos):
        if not sesion.tiene_permiso("hardware.detail"):
            return
        self._leer_en_hilo(caja, lambda: datos(revelar=True))
        self.after(10_000, lambda: self._leer_en_hilo(caja, datos))

    def _borrar_cache(self, aviso):
        """Borra solo las carpetas __pycache__ de SCS; se regeneran solas."""
        if not sesion.tiene_permiso("kernel.cleanup"):
            return
        borradas = 0
        for carpeta in list(RAIZ.rglob("__pycache__")):
            if ".git" not in carpeta.parts and not carpeta.is_symlink():
                shutil.rmtree(carpeta, ignore_errors=True)
                borradas += not carpeta.exists()
        aviso.configure(text=f"Caché borrada: {borradas} carpetas.")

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

        turno = self._turnos[caja] = self._turnos.get(caja, 0) + 1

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
            if vigente() and self._turnos[caja] == turno:
                poner(salida[0])

        poner("Leyendo…")
        threading.Thread(target=correr, daemon=True).start()
        self.after(200, esperar)
