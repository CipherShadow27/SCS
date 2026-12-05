"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     setup_db.py
@Description: configuración de la base de datos
============================================================
"""

import sqlite3
import hashlib

def add_user(username, password, nodes):
    # Generar el hash de la contraseña para que coincida con el AuthManager
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    conn = sqlite3.connect('bigshadow.db')
    cursor = conn.cursor()
    
    try:
        # Insertar el usuario
        cursor.execute("INSERT OR REPLACE INTO users (username, password_hash) VALUES (?, ?)", 
                       (username, password_hash))
        
        # Insertar los nodos autorizados
        for node in nodes:
            cursor.execute("INSERT OR REPLACE INTO authorized_nodes (username, node_name) VALUES (?, ?)", 
                           (username, node))
            
        conn.commit()
        print(f"SYSTEM: User '{username}' and nodes {nodes} registered successfully.")
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
    finally:
        conn.close()

# Ejemplo de uso:
if __name__ == "__main__":
    # Cambia esto por tus datos reales
    add_user("admin", "1234", ["ShadowUmbrall"])
    add_user("wolf", "admin123", ["NeuralXUmbra"])