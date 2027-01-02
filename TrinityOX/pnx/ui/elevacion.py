"""Permiso de administrador para una revisión: pkexec y, si no puede elevar, sudo con contraseña."""
import os
import shlex
import shutil
import stat

import customtkinter as ctk


def _sin_privilegios_nuevos():
    """True si el entorno prohíbe elevar: ni sudo ni pkexec pueden funcionar."""
    try:
        with open("/proc/self/status", encoding="utf-8") as estado:
            return any(l.split() == ["NoNewPrivs:", "1"] for l in estado)
    except OSError:
        return False


def _pkexec_util(ruta):
    try:
        return bool(os.stat(ruta).st_mode & stat.S_ISUID)
    except OSError:
        return False


def con_permiso(padre, orden, lanzar, cancelar):
    """Llama lanzar(comando, entrada) o cancelar(motivo). La contraseña no se guarda."""
    if os.geteuid() == 0:
        return lanzar(orden, None)
    if _sin_privilegios_nuevos():  # no pedir una contraseña que no puede servir
        return cancelar(
            "SCS arrancó en un entorno que bloquea los permisos de administrador (NoNewPrivs). "
            "Ejecútalo en tu terminal:\n  sudo " + shlex.join(orden))
    pkexec, sudo = shutil.which("pkexec"), shutil.which("sudo")
    if pkexec and _pkexec_util(pkexec):
        return lanzar([pkexec, *orden], None)
    if not sudo:
        return cancelar("No hay pkexec utilizable ni sudo en este equipo.")

    ventana = ctk.CTkToplevel(padre)
    ventana.title("Permiso de administrador")
    ventana.geometry("380x170")
    ventana.resizable(False, False)
    ventana.transient(padre.winfo_toplevel())
    ctk.CTkLabel(ventana, text="SMART completo necesita permisos de administrador.\nContraseña de sudo:",
                 text_color="#00ff66").pack(pady=(18, 8))
    campo = ctk.CTkEntry(ventana, show="•", width=260)
    campo.pack()
    fila = ctk.CTkFrame(ventana, fg_color="transparent")
    fila.pack(pady=14)

    def aceptar(_=None):
        clave = campo.get()
        campo.delete(0, "end")
        ventana.destroy()
        lanzar([sudo, "-S", "-k", "-p", "", "--", *orden], clave + "\n")

    def salir(_=None):
        ventana.destroy()
        cancelar("Cancelaste la autorización.")

    ctk.CTkButton(fila, text="Autorizar", width=120, command=aceptar).pack(side="left", padx=6)
    ctk.CTkButton(fila, text="Cancelar", width=120, fg_color="#1c222d", command=salir).pack(side="left", padx=6)
    campo.bind("<Return>", aceptar)
    ventana.bind("<Escape>", salir)
    ventana.protocol("WM_DELETE_WINDOW", salir)
    ventana.after(150, lambda: ventana.winfo_exists() and (ventana.grab_set(), campo.focus_force()))
