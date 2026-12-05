"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     auth.py
 @Description:  validacion de credenciales
 ============================================================
"""


import getpass
import subprocess


class AuthManager:
    """
    Gestiona la autenticación del operador.
    """

    @staticmethod
    def current_user() -> str:
        """
        Devuelve el usuario actual del sistema.
        """
        return getpass.getuser()

    @staticmethod
    def authenticate(password: str) -> bool:
        """
        Valida la contraseña del usuario actual
        utilizando sudo.
        """

        command = ["sudo", "-S", "-k", "true"]

        process = subprocess.run(
            command,
            input=password + "\n",
            text=True,
            capture_output=True
        )

        return process.returncode == 0
