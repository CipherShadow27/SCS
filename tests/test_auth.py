"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     test_auth.py
 @Description: vvalidador de credenciales
 ============================================================
"""

from logic.auth import AuthManager
import getpass

print("--------------------------------")

print("Usuario:", AuthManager.current_user())

password = getpass.getpass("Contraseña: ")

if AuthManager.authenticate(password):

    print("Acceso permitido")

else:

    print("Acceso denegado")

