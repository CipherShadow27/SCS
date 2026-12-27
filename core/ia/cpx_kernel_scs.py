"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     cpx_kernel_scs.py
 @Description: Nucleo Cerberus. Identidad y clave viven en
               auth_manager/roles_db (unica fuente); aqui
               viven TOTP, cuarentena y telemetria XNX.
============================================================
"""

import hashlib
import hmac
import logging
import os
import platform
import time

import pyotp
import qrcode
from pathlib import Path
from PIL import Image

from core import auth_manager


class CypherKernel:
    """Núcleo criptográfico de CypherX con telemetría de XentinelX."""

    def __init__(self, xentinel_log="logs/xentinel_audit.log", cerberus_lock="cerberus.lock"):
        self.xentinel_log = xentinel_log
        self.cuarentena_segundos = 30
        self.intentos_hostiles = 0
        self.fauces_max_intentos = 3
        self.iteraciones_pbkdf2 = 310000
        self.bsl_salt = os.getenv("BSL_SALT", "Cerberus_TrinityOX_2026").encode("utf-8")

        self.xentinel = logging.getLogger("XentinelWatcher")
        self.xentinel.setLevel(logging.INFO)
        if not self.xentinel.handlers:
            Path(self.xentinel_log).parent.mkdir(parents=True, exist_ok=True)
            handler = logging.FileHandler(self.xentinel_log, encoding="utf-8")
            handler.setFormatter(logging.Formatter(
                "[%(asctime)s] [XENTINEL//%(levelname)s] %(message)s", datefmt="%H:%M:%S"))
            self.xentinel.addHandler(handler)

        # TOTP: sin semilla en entorno no hay 2FA enrolado; nunca respaldo en codigo.
        self.totp_semilla = os.getenv("BSL_TOTP_SEED", "").strip()
        self.totp_motor = pyotp.TOTP(self.totp_semilla) if self.totp_semilla else None
        self.operador_autorizado = os.getenv("BSL_OPERADOR", "")

    def _forjar_hash(self, secreto: str) -> str:
        return hashlib.pbkdf2_hmac(
            "sha256", secreto.encode("utf-8"), self.bsl_salt, self.iteraciones_pbkdf2).hex()

    def generar_qr_vinculacion(self, operador: str = "") -> Image.Image:
        if not self.totp_motor:
            raise RuntimeError("2FA no enrolado: define BSL_TOTP_SEED en tu .env local")
        uri = self.totp_motor.provisioning_uri(
            name=operador or self.operador_autorizado or "operador",
            issuer_name="BigShadowLabs_TrinityOX")
        qr = qrcode.QRCode(box_size=6, border=2)
        qr.add_data(uri); qr.make(fit=True)
        return qr.make_image(fill_color="#00f0ff", back_color="#090a0f").convert("RGB")

    def _activar_sello_cuarentena(self, hasta: float):
        with open("cerberus.lock", "w") as f:
            f.write(str(hasta))

    def _levantar_cuarentena(self):
        self.intentos_hostiles = 0
        if os.path.exists("cerberus.lock"):
            os.remove("cerberus.lock")

    def consultar_cuarentena(self) -> int:
        if not os.path.exists("cerberus.lock"):
            return 0
        try:
            limite = float(open("cerberus.lock").read().strip())
            restante = int(limite - time.time())
            if restante <= 0:
                self._levantar_cuarentena(); return 0
            return restante
        except ValueError:
            return 0

    def validar_tres_cabezas(self, operador: str, clave: str, codigo_2fa: str) -> dict:
        """Cabeza 1+2: auth_manager/roles_db. Cabeza 3: TOTP si esta enrolado."""
        en_cuarentena = self.consultar_cuarentena()
        if en_cuarentena > 0:
            self.xentinel.warning(f"SONDEO DURANTE PERIMETRO SELLADO | Objetivo: '{operador}'")
            return {"estado": "SELLADO", "segundos": en_cuarentena}

        resultado = auth_manager.autenticar(operador, clave)
        del clave
        identidad_ok = bool(resultado and resultado.get("ok", True)) if isinstance(resultado, dict) else bool(resultado)
        totp_ok = True
        if self.totp_motor:
            totp_ok = self.totp_motor.verify((codigo_2fa or "").strip(), valid_window=1)

        if identidad_ok and totp_ok:
            self._levantar_cuarentena()
            self.xentinel.info(
                f"PERIMETRO ABIERTO // ACCESO CONCEDIDO | Operador: '{operador}' | Nodo: {platform.node()}")
            return {"estado": "CONCEDIDO", "sesion": resultado}

        vector = "POSIBLE_SUPLANTACION_SIN_2FA" if identidad_ok else "CREDENCIAL_INVALIDA"
        self.intentos_hostiles += 1
        restantes = self.fauces_max_intentos - self.intentos_hostiles
        if restantes <= 0:
            self._activar_sello_cuarentena(time.time() + self.cuarentena_segundos)
            self.xentinel.critical(
                f"CYPHERX: CONTRAMEDIDA ACTIVA ({self.cuarentena_segundos}s) | Vector: {vector} | Alias: '{operador}'")
            return {"estado": "SELLADO", "segundos": self.cuarentena_segundos}
        self.xentinel.warning(f"ANOMALIA DETECTADA [{vector}] | Alias: '{operador}' | Oportunidades: {restantes}")
        return {"estado": "DENEGADO", "restantes": restantes}

    def protocolo_fixer_override(self, codigo_fixer: str, nueva_clave: str, operador: str = "") -> bool:
        """Recuperacion FIXER contra la BD, codigo de un solo uso."""
        if len(nueva_clave) < 6 or not operador:
            self.xentinel.warning("FIXER_OVERRIDE ABORTADO | falta operador o clave corta")
            return False
        ok = auth_manager.usar_codigo_recuperacion(operador, codigo_fixer.strip(), nueva_clave)
        if ok:
            self._levantar_cuarentena()
            self.xentinel.critical(f"FIXER_OVERRIDE EJECUTADO | Operador: '{operador}'")
        else:
            self.xentinel.error("INTENTO DE INTRUSION EN FIXER_OVERRIDE | Codigo invalido o quemado")
        return bool(ok)
