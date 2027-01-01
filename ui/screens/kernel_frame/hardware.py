"""KERNEL · HARDWARE: datos reales del equipo y registros, según el rol."""
import threading
from pathlib import Path

import customtkinter as ctk

from core import sesion
from . import sistema

RAIZ = Path(__file__).resolve().parents[3]


class Hardware:
    def _build_hardware(self):
        f = ctk.CTkFrame(self.content_area, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        caja = ctk.CTkTextbox(f, fg_color="#06080c", text_color="#cbd5e1",
                              font=ctk.CTkFont(family="JetBrains Mono", size=10))
        caja.pack(fill="both", expand=True, padx=16, pady=14)
        caja.insert("end", "Leyendo el equipo…")
        caja.configure(state="disabled")
        detalle = sesion.tiene_permiso("hardware.detail")
        ver_logs = sesion.tiene_permiso("audit.view")
        salida = []

        def leer():
            try:
                d = sistema.datos_sistema(RAIZ)
                claves = ["interfaz", "uptime", "kernel", "disco", "ram", "ufw", "actualizaciones"]
                if detalle:
                    d["gateway"] = sistema.enmascarar_ip(d["gateway"])
                    d["ip_publica"] = sistema.enmascarar_ip(d["ip_publica"])
                    claves += ["gateway", "ip_publica", "puertos", "servicios_fallidos"]
                texto = "\n".join(f"{c.replace('_', ' ').upper()}: {d[c]}" for c in claves)
                texto += "\n\n" + (sistema.leer_logs(RAIZ) if ver_logs else "Registros: tu rol no permite verlos.")
            except Exception as error:
                texto = f"NO VALIDADO: {error}"
            salida.append(texto)

        def pintar():
            if not salida:
                return self.after(300, pintar)
            caja.configure(state="normal")
            caja.delete("1.0", "end")
            caja.insert("end", salida[0])
            caja.configure(state="disabled")

        threading.Thread(target=leer, daemon=True).start()
        self.after(300, pintar)
        return f
