# glitch_demo.py — prueba de ui/widgets/glitch.py sin tocar SCS_App
#
# Corre:  python3 glitch_demo.py
# No toca tu app: es una ventana aparte de 1000x600, con el mismo
# negro #0a0a0a y los colores de TrinityOX. Cierra con la X.
#
# Verás:
#  - "TrinityOX" con glitch de texto cada ~7 s
#  - "CERBERUS" con glitch más frecuente, cada ~4 s
#  - Una línea de terminal que se corrompe y se corrige
#  - Un LED que parpadea entre verde y gris

import sys
from pathlib import Path

import customtkinter as ctk

# Permite correr el demo desde ~/Descargas, sin instalar nada:
# busca glitch.py en la misma carpeta que este archivo.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from glitch import GlitchLabel, glitch_texto, parpadeo  # noqa: E402

ctk.set_appearance_mode("dark")

app = ctk.CTk()
app.geometry("1000x600")
app.title("Glitch — demo SCS_App")
app.configure(fg_color="#0a0a0a")

# Título principal: glitch suave, cada 7 segundos.
GlitchLabel(
    app, texto="TrinityOX", color="#00ff88",
    fuente=("Consolas", 44, "bold"),
    intervalo_ms=7000, duracion_ms=180,
).pack(pady=(80, 4))

ctk.CTkLabel(
    app, text="Protegiendo la manada con garras digitales",
    font=("Consolas", 14), text_color="#888888",
).pack(pady=(0, 40))

# Segundo título: glitch más seguido, para comparar.
GlitchLabel(
    app, texto="CERBERUS // ACCESO RESTRINGIDO", color="#ff3b30",
    fuente=("Consolas", 20, "bold"),
    intervalo_ms=4000, duracion_ms=150,
).pack(pady=(0, 40))

# Terminal de ejemplo: una línea que se corrompe y se corrige.
terminal = ctk.CTkTextbox(app, width=680, height=90,
                          fg_color="#111111", text_color="#00e5ff",
                          font=("Consolas", 13))
terminal.pack(pady=(0, 20))
linea = "root@shadowcore:~$ CypherX: 'Escaneo completo. Sin intrusos.'"
terminal.insert("1.0", linea + "\n")
terminal.insert("2.0", "root@shadowcore:~$ _")


def _corromper_terminal():
    # Borra la primera línea, escribe la corrupta, y a los 120 ms
    # la vuelve a escribir bien. Así se ve el glitch en la terminal.
    terminal.delete("1.0", "1.end")
    terminal.insert("1.0", glitch_texto(linea, intensidad=6) + "\n")
    app.after(120, _restaurar_terminal)
    app.after(6000, _corromper_terminal)


def _restaurar_terminal():
    terminal.delete("1.0", "1.end")
    terminal.insert("1.0", linea + "\n")


app.after(3000, _corromper_terminal)

# LED que parpadea: un ejemplo de parpadeo() con un label.
led = ctk.CTkLabel(app, text="● EN GUARDIA", font=("Consolas", 16, "bold"),
                   text_color="#00ff88")
led.pack(pady=(10, 0))
_detener_led = parpadeo(led, "#00ff88", "#333333", intervalo_ms=1200)

ctk.CTkLabel(
    app, text="Cierra la ventana para salir. Si te gusta, se integra en login / Génesis / módulos.",
    font=("Consolas", 12), text_color="#666666",
).pack(side="bottom", pady=20)

app.mainloop()
