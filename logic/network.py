"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     network.py
 @Description: validacion de red
 ============================================================
"""


import socket

def is_connected(host="8.8.8.8", port=53, timeout=3):
    """
    Verifica la conexión a internet intentando conectar
    con los DNS de Google (8.8.8.8).
    """
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
        return True
    except socket.error:
        return False
