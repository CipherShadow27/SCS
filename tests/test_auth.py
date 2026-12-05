from logic.auth import AuthManager
import getpass

print("--------------------------------")

print("Usuario:", AuthManager.current_user())

password = getpass.getpass("Contraseña: ")

if AuthManager.authenticate(password):

    print("Acceso permitido")

else:

    print("Acceso denegado")

