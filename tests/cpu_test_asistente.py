#!/usr/bin/env python3
# cpu_test_asistente.py — prueba temporal del aviso de CPU de XentinelX
#
# Para qué: subir el CPU a >80% sostenido 10 s, para que salga
# la tarjeta de XentinelX en Génesis.
# Solo ocupa CPU, no escribe nada, no toca disco ni red.
#
# Uso:
#   python3 cpu_test_asistente.py
#
# Ocupa 3 de los 4 núcleos por 20 s, luego para solo.
# Ctrl+C lo para antes. Si se pone lento, Ctrl+C y listo.

import multiprocessing
import time


def _quemar(segundos):
    fin = time.time() + segundos
    x = 0
    while time.time() < fin:
        x += 1
    return x


if __name__ == "__main__":
    print("Subiendo CPU a >80% por 20 s, para probar el aviso de XentinelX...")
    print("No cierres SCS_App. La tarjeta debe salir a los ~10 s en Génesis.")
    print("Ctrl+C para parar antes.")
    procesos = []
    for _ in range(3):  # 3 de 4 núcleos, deja 1 libre para la app
        p = multiprocessing.Process(target=_quemar, args=(20,))
        p.start()
        procesos.append(p)
    for p in procesos:
        p.join()
    print("Listo, CPU liberado. Ya puedes cerrar esto.")
