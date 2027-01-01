"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.2.5-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     scs_cpx_forge.py
 @Description: Forja CLI Cerberus: semilla TOTP 128 bits
               para .env local. No escribe nada, no toca
               la BD: identidad y clave viven en
               auth_manager/roles_db.
============================================================
"""

import secrets
import string

import pyotp


def generar_codigo_fixer() -> str:
    alfabeto = string.ascii_uppercase + string.digits
    bloque = "".join(secrets.choice(alfabeto) for _ in range(4))
    return f"FXR-{bloque}"


def main():
    print("\n" + "=" * 60)
    print("  BIGSHADOW LABS // FORJA CERBERUS & CYPHERX")
    print("=" * 60)
    operador = input("\n[1] Alias del Operador (tu usuario de la BD): ").strip()
    if not operador:
        print("    [!] XentinelX: alias requerido.")
        return

    # Semilla TOTP de 128 bits (32 caracteres Base32)
    totp_seed = pyotp.random_base32(length=32)

    print("\n" + "-" * 60)
    print("  PEGA ESTO EN TU .env LOCAL (nunca en repo ni chat)")
    print("-" * 60)
    print(f'BSL_OPERADOR="{operador}"')
    print(f'BSL_TOTP_SEED="{totp_seed}"')
    print("\n  Luego abre el QR en Cerberus y vincula tu app 2FA.")
    print("  Sin BSL_TOTP_SEED en .env, entras solo con usuario+clave.")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
