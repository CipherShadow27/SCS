"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     auth_manager.py
@Description: gestor de autenticación
============================================================
"""
import sqlite3
import socket
import hashlib
from core.resource_manager import Database

class AuthManager:
    @staticmethod
    def verify_access(username, password):
        conn = sqlite3.connect(Database.BSL)
        cursor = conn.cursor()
        
        try:
            # Consultar usuario
            cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            
            if not row:
                return False, "User not found."

            # Verificar contraseña
            if row[0] != hashlib.sha256(password.encode()).hexdigest():
                return False, "Invalid credentials."

            # Verificar nodo
            current_node = socket.gethostname()
            cursor.execute("SELECT node_name FROM authorized_nodes WHERE username = ? AND node_name = ?", 
                        (username, current_node))
            if not cursor.fetchone():
                return False, f"Unauthorized Node: {current_node}"
            
            return True, "Access Granted"
        
        finally:
            conn.close()