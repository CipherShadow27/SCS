#!/usr/bin/env python3
# ram_test_asistente.py — prueba temporal del aviso de RAM de XentinelX
#
# Para qué: subir la RAM de ~3.8 GB a >85% (4.09 GB de 4.81 GB)
# sin cerrar tus apps, para que salga la tarjeta de XentinelX.
# Solo ocupa RAM, no escribe nada, no toca disco, no toca la red.
#
# Uso:
#   python3 ram_test_asistente.py
#   # o con más MB si 600 no basta:
#   python3 ram_test_asistente.py 800
#
# Se queda 30 s y luego libera solo. Ctrl+C lo para antes.
# Si el sistema se pone lento, Ctrl+C y listo, no pasa nada.

import sys
import time

mb = int(sys.argv[1]) if len(sys.argv) > 1 else 600
print(f"Reservando {mb} MB de RAM por 30 s, para probar el aviso de XentinelX...")
print("No cierres SCS_App. La tarjeta debe salir en Génesis.")
print("Ctrl+C para parar antes.")

# bytearray real, no solo un número: así sí sube la RAM en free -h
bloque = bytearray(mb * 1024 * 1024)
# Tocar la memoria para que el sistema la cuente como usada
for i in range(0, len(bloque), 4096):
    bloque[i] = 1

for quedan in range(30, 0, -1):
    print(f"  quedan {quedan} s, RAM reservada: {mb} MB", end="\r", flush=True)
    time.sleep(1)

print("\nLiberando RAM. Listo, ya puedes cerrar esto.")
del bloque
time.sleep(1)
