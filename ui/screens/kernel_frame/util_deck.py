"""KERNEL · UTIL_DECK: scripts de TrinityOX/util_deck, según el rol de la sesión."""
import re
import subprocess
import threading
from pathlib import Path
import customtkinter as ctk

from core import sesion
from TrinityOX import util_deck

CARPETA = Path(__file__).resolve().parents[3] / "TrinityOX" / "util_deck"
# (archivo, título, descripción, se puede lanzar desde la app)
SCRIPTS = (
    ("scs_audit_archives.sh", "AUDIT ARCHIVES", "Revisa comprimidos viejos sin abrirlos.", True),
    ("scs_find_duplicates.sh", "FIND DUPLICATES", "Busca archivos repetidos sin borrar nada.", True),
    ("scs_legacy_check.sh", "LEGACY CHECK", "Verifica si una ISO o USB arranca en BIOS Legacy.", True),
    ("scs_hex2ansi.sh", "HEX → ANSI", "Convierte un color HEX a ANSI 256.", True),
    ("scs_text2bin.sh", "TEXT → BIN", "Convierte texto a binario.", True),
    ("scs_siphon.sh", "SIPHON", "Comparte una carpeta en la red local.", False),
    ("scs_usb_forge.sh", "USB FORGE", "Crea un USB booteable. Escribe en el USB.", False),
)


AYUDA = {
    "scs_audit_archives.sh": "Ingresa la carpeta a revisar (vacío: opción por defecto).",
    "scs_find_duplicates.sh": "Ingresa la carpeta donde buscar (vacío: opción por defecto).",
    "scs_legacy_check.sh": "Ingresa la ruta de la ISO o del USB.",
    "scs_hex2ansi.sh": "Ingresa el color en formato #ffffff",
    "scs_text2bin.sh": "Ingresa el texto a transformar.",
    "scs_siphon.sh": "Comparte en red: ejecútalo en tu terminal.",
    "scs_usb_forge.sh": "Escribe en el USB: ejecútalo en tu terminal.",
}


class UtilDeck:
    _util_actual = None
    def _build_util_deck(self):
        f = ctk.CTkFrame(self.content_area, fg_color="transparent")
        f.grid_columnconfigure(0, weight=55)
        f.grid_columnconfigure(1, weight=45)
        f.grid_rowconfigure(0, weight=1)
        fuente = ctk.CTkFont(family="JetBrains Mono", size=10)
        izq = ctk.CTkFrame(f, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        izq.grid(row=0, column=0, padx=(0, 6), sticky="nsew")
        self.util_term = ctk.CTkTextbox(izq, fg_color="#06080c", text_color="#00ff66", font=fuente)
        self.util_term.pack(fill="both", expand=True, padx=10, pady=10)
        self.util_arg = ctk.CTkEntry(izq, placeholder_text="Dato para el script (ruta, color o texto)", font=fuente)
        self.util_arg.pack(fill="x", padx=10, pady=(0, 10))
        self.util_arg.bind("<Return>", lambda _e: self._util_actual and self._util_lanzar(self._util_actual))
        lista = ctk.CTkScrollableFrame(f, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        lista.grid(row=0, column=1, padx=(6, 0), sticky="nsew")
        if not sesion.tiene_permiso("util_deck.view"):
            self._util_escribir("Tu rol no permite ver las utilidades.")
            return f
        puede = sesion.tiene_permiso("util_deck.run")
        self._util_escribir("Selecciona un script." if puede else "Tu rol solo permite consultar.")
        for archivo, titulo, desc, directo in SCRIPTS:
            card = ctk.CTkFrame(lista, fg_color="#0e1219", corner_radius=8, border_width=1, border_color="#1c2330")
            card.pack(fill="x", padx=8, pady=5)
            ctk.CTkLabel(card, text=titulo, font=fuente, text_color="#38bdf8", anchor="w").pack(fill="x", padx=10, pady=(8, 2))
            ctk.CTkLabel(card, text=desc, font=fuente, text_color="#94a3b8", wraplength=280,
                        justify="left", anchor="w").pack(fill="x", padx=10, pady=(0, 6))
            ctk.CTkButton(card, text="Seleccionar", height=26, font=fuente,
                        fg_color="#141a24", hover_color="#1f2938",
                        state="normal" if puede else "disabled",
                        command=lambda a=archivo, n=titulo, d=directo: self._util_elegir(a, n, d)
                        ).pack(fill="x", padx=10, pady=(0, 8))
        return f

    def _util_escribir(self, texto):
        self.util_term.configure(state="normal")
        self.util_term.insert("end", texto + "\n")
        self.util_term.see("end")
        self.util_term.configure(state="disabled")

    def _util_limpiar(self):
        self.util_term.configure(state="normal")
        self.util_term.delete("1.0", "end")
        self.util_term.configure(state="disabled")

    def _util_elegir(self, archivo, titulo, directo):
        self._util_actual = archivo if directo else None
        self._util_limpiar()
        self.util_arg.delete(0, "end")
        self._util_escribir(f"{titulo}\n{AYUDA[archivo]}")
        if directo:
            self._util_escribir("Presiona Enter para ejecutar.")
            self.util_arg.focus_set()
        else:
            self._util_escribir(f"\n  bash '{CARPETA / archivo}'")

    def _util_lanzar(self, archivo):
        if not sesion.tiene_permiso("util_deck.run"):
            return self._util_escribir("Tu rol no permite ejecutar utilidades.")
        ruta = CARPETA / archivo
        dato = self.util_arg.get().strip()
        self._util_limpiar()
        self._util_escribir(f"{AYUDA[archivo]}\n> {archivo}")
        salida = []

        def correr():
            try:
                r = subprocess.run(["bash", str(ruta)] + ([dato] if dato else []), input=dato + "\n",
                                capture_output=True, text=True, errors="replace",
                                timeout=120, start_new_session=True)
                texto = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr)
                salida.append(f"{texto.rstrip()}\n[código {r.returncode}]")
            except Exception as error:
                salida.append(f"[!!] {error}")

        def esperar():
            if salida:
                self._util_escribir(salida[0])
            else:
                self.after(200, esperar)

        threading.Thread(target=correr, daemon=True).start()
        self.after(200, esperar)
