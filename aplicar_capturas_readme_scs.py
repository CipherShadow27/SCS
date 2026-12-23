#!/usr/bin/env python3
"""Añade capturas 08/09 a la galería del README (01-07 ya existen)."""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path.cwd()
TARGET = ROOT / "README.md"
BACKUP = ROOT / ".scs_respaldo_local" / "capturas_readme_v1"
MARK = "08-kernel-herramientas.png"

OLD = '''<td width="50%"></td>
</tr>
</table>
<!-- readme-screenshots-scs:fin -->'''
NEW = '''<td width="50%" valign="top"><a href="docs/screenshots/08-kernel-herramientas.png"><img src="docs/screenshots/08-kernel-herramientas.png" alt="KERNEL UTIL_DECK con utilidades del sistema y laboratorio." width="100%"></a><br><strong>KERNEL — herramientas.</strong> UTIL_DECK con utilidades del sistema y laboratorio.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/screenshots/09-genesis-alerta-xnx.png"><img src="docs/screenshots/09-genesis-alerta-xnx.png" alt="Génesis en turno matutino con tarjeta discreta de restricción XentinelX nivel 3." width="100%"></a><br><strong>Génesis — alerta XentinelX.</strong> Tarjeta discreta de restricción por capacidad, con Ver en XNX y Entendido.</td>
<td width="50%"></td>
</tr>
</table>
<!-- readme-screenshots-scs:fin -->'''


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--diagnostico", action="store_true")
    parser.add_argument("--revertir", action="store_true")
    args = parser.parse_args()
    if args.revertir:
        saved = BACKUP / TARGET.name
        if not saved.is_file():
            print("No existe respaldo capturas_readme_v1; no se tocó nada.", file=sys.stderr)
            return 1
        shutil.copy2(saved, TARGET)
        shutil.rmtree(BACKUP)
        print("Galería README revertida (las imágenes quedan).")
        return 0
    text = TARGET.read_text(encoding="utf-8")
    if MARK in text:
        print("Capturas 08/09 ya están en el README; no se tocó nada.")
        return 0
    if text.count(OLD) != 1:
        print("Abortado sin tocar nada: ancla de galería no única.", file=sys.stderr)
        return 1
    if args.diagnostico:
        print("Capturas 08/09: pendiente, ancla lista.")
        return 0
    if BACKUP.exists():
        print("Abortado sin tocar nada: ya existe respaldo.", file=sys.stderr)
        return 1
    BACKUP.mkdir(parents=True)
    shutil.copy2(TARGET, BACKUP / TARGET.name)
    TARGET.write_text(text.replace(OLD, NEW, 1), encoding="utf-8")
    print("Capturas 08/09 añadidas a la galería del README.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
