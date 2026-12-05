import hashlib
password = "****" # Pon aquí la que quieras usar
print(hashlib.sha256(password.encode()).hexdigest())