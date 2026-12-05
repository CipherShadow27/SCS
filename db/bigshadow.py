import sqlite3

def init_db():
    conn = sqlite3.connect('bigshadow.db')
    cursor = conn.cursor()
    # Crear tabla de usuarios
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                      (username TEXT PRIMARY KEY, password_hash TEXT)''')
    # Crear tabla de nodos autorizados
    cursor.execute('''CREATE TABLE IF NOT EXISTS authorized_nodes 
                      (username TEXT, node_name TEXT)''')
    conn.commit()
    conn.close()

init_db()