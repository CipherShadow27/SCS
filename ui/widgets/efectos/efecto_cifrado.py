"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
<<<<<<< HEAD
 @Module:     efecto_cifrado.py
 @Description: Animación de cifrado sobre la contraseña al
               ingresar; el usuario público queda legible.
============================================================
=======
 @Module:     .py
 @Description: 
 ============================================================
>>>>>>> d816ae4eda88d23da24a38549963ff04bdc7496a
"""

import random
import string

CARACTERES_CIPHER = string.hexdigits.upper() + "#$%&@*!?"

def animar_codificacion_campo(
    entry, texto_original, callback_fin=None, paso=0, max_pasos=26
):
  """
    Transforma visualmente el texto de un CTkEntry en una cadena cifrada
    sin alterar el valor original capturado previamente.
    """
  if not texto_original:
    if callback_fin:
      callback_fin()
    return

  largo = len(texto_original)

  if paso < max_pasos:
    # Mezcla caracteres aleatorios que se van estabilizando
    fijos = int((paso / max_pasos) * largo)
    parte_estable = "".join(
        random.choice("0123456789ABCDEF") for _ in range(fijos)
    )
    parte_ruido = "".join(
        random.choice(CARACTERES_CIPHER) for _ in range(largo - fijos)
    )

    entry.configure(state="normal")
    entry.delete(0, "end")
    entry.insert(0, parte_estable + parte_ruido)
    entry.configure(state="disabled")

    entry.after(
        35,
        animar_codificacion_campo,
        entry,
        texto_original,
        callback_fin,
        paso + 1,
        max_pasos,
    )
  else:
    # Resultado visual final tipo hash
    hash_visual = "".join(
        random.choice("0123456789ABCDEF") for _ in range(max(largo, 12))
    )
    entry.configure(state="normal")
    entry.delete(0, "end")
    entry.insert(0, f"0x{hash_visual}")
    entry.configure(state="disabled")

    if callback_fin:
      callback_fin()

def restaurar_campo(entry, texto_original="", es_password=False):
  """Devuelve el campo a su estado editable normal si el login falla."""
  entry.configure(state="normal", show="*" if es_password else "")
  entry.delete(0, "end")
  if texto_original:
    entry.insert(0, texto_original)
