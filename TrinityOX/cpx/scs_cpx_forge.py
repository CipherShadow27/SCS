"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     scs_cpx_forge.py
 @Description: Forja credenciales para Cerberus y cypher
 ============================================================
"""

import getpass
import hashlib
import secrets
import string
import pyotp

ITERACIONES_PBKDF2 = 310000

def forjar_hash_pbkdf2(secreto: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", secreto.encode("utf-8"), salt, ITERACIONES_PBKDF2)
    return dk.hex()

def generar_codigo_fixer() -> str:
    alfabeto = string.ascii_uppercase + string.digits
    bloque1 = "".join(secrets.choice(alfabeto) for _ in range(4))
    bloque2 = "".join(secrets.choice(alfabeto) for _ in range(4))
    return f"FXR-{bloque1}-{bloque2}"

def main():
    print("\n" + "=" * 60)
    print("  BIGSHADOW LABS // FORJA DE CREDENCIALES CERBERUS & CYPHERX")
    print("=" * 60)

    operador = input("\n[1] Alias del Operador (ej. root): ").strip() or "root"

    while True:
        clave = getpass.getpass("[2] Clave Maestra (oculta, mín. 6 caracteres): ")
        if len(clave) < 6:
            print("    [!] XentinelX: Entropía insuficiente. Usa al menos 6 caracteres.")
            continue
        confirmar = getpass.getpass("[3] Confirmar Clave Maestra: ")
        if clave != confirmar:
            print("    [!] XentinelX: Las firmas no coinciden. Intenta de nuevo.")
            continue
        break

    # 1. Forjar Salt aleatorio de 16 bytes
    bsl_salt_str = secrets.token_hex(16)
    bsl_salt_bytes = bsl_salt_str.encode("utf-8")

    # 2. Derivar hash PBKDF2-HMAC-SHA256
    clave_hash = forjar_hash_pbkdf2(clave, bsl_salt_bytes)
    del clave, confirmar

    # 3. Generar semilla TOTP Base32 para Cerberus 2FA
    totp_seed = pyotp.random_base32()

    # 4. Generar 3 códigos de anulación Fixer de un solo uso
    codigos_fixer = [generar_codigo_fixer() for _ in range(3)]
    codigos_fixer_str = ",".join(codigos_fixer)

    print("\n" + "-" * 60)
    print("  CÓDIGOS DE ANULACIÓN FIXER (1 SOLO USO · GUARDAR EN BÓVEDA)")
    print("-" * 60)
    for codigo in codigos_fixer:
        print(f"  -> {codigo}")

    print("\n" + "-" * 60)
    print("  VARIABLES DE ENTORNO BSL_* PARA TU LANZADOR (iniciar.sh)")
    print("-" * 60)
    print(f'export BSL_OPERADOR="{operador}"')
    print(f'export BSL_SALT="{bsl_salt_str}"')
    print(f'export BSL_CLAVE_HASH="{clave_hash}"')
    print(f'export BSL_TOTP_SEED="{totp_seed}"')
    print(f'export BSL_FIXER_CODES="{codigos_fixer_str}"')
    print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
