"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     main.py
@Description: enter point.
============================================================
"""
# main.py
from core.app import BigShadowApp

if __name__ == "__main__":
    # Instanciamos la clase que contiene toda la lógica de flujo de ventanas
    app = BigShadowApp()
    
    # Iniciamos el
    # bucle principal de la aplicación
    app.mainloop()