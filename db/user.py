import hashlib
password = "1234" # Pon aquí la que quieras usar
print(hashlib.sha256(password.encode()).hexdigest())