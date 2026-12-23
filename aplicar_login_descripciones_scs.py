#!/usr/bin/env python3
"""LOGIN-DESCRIPCIONES-V1: descripciones TrinityOX del login.

Alinea el lateral derecho del login con el README oficial
(seccion TrinityOX) y con las tarjetas de Genesis ya validadas,
en dos lineas cortas para conservar el tamano de imagen y la
composicion actual:

- PrimeNodeX: Logica, lider y arquitecto /
  Contacto directo - siempre deja un plan
- XentinelX: Vision y centinela /
  Vigilancia - ingenieria social
- CypherX: Defensa y guardian /
  Respuesta inmediata ante riesgo alto

Quita la etiqueta "GENESIS // BETA" bajo la mini terminal
izquierda: la version ya se declara una sola vez al pie del
login, que queda intacto. No toca autenticacion, terminal,
tarjeta central, imagenes, colores ni navegacion.

Uso en la raiz de SCS:
  python3 aplicar_login_descripciones_scs.py --diagnostico
  python3 aplicar_login_descripciones_scs.py
  python3 aplicar_login_descripciones_scs.py --revertir
Todo-o-nada: si un ancla no coincide, aborta sin tocar nada.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path.cwd()
BACK = Path('/tmp/scs_login_descripciones_respaldo')
MARK = 'LOGIN-DESCRIPCIONES-V1'
LOGIN = 'ui/login_frame.py'
ARCHIVOS = [LOGIN]

# Tuplas actuales del lateral derecho. Se acepta el nombre
# historico Xentinel-PrimeX por si una copia local aun lo trae;
# el resultado siempre deja XentinelX.
RE_DESCRIPCIONES = re.compile(
    r'(?P<indent>[ ]*)\("assets/images/trinityox/pnx/pnx\.png", '
    r'"PrimeNodeX", "L\u00f3gica / decisiones", VERDE\),\n'
    r'(?P=indent)\("assets/images/trinityox/xnx/xnx\.png", '
    r'"Xentinel(?:-Prime)?X", "Visi\u00f3n / an\u00e1lisis", MORADO\),\n'
    r'(?P=indent)\("assets/images/trinityox/cpx/cpx\.png", '
    r'"CypherX", "Defensa / seguridad", ROJO\),\n'
)


def descripciones_nuevas(indent):
    return (
        f'{indent}# LOGIN-DESCRIPCIONES-V1 roles README/web, dos lineas.\n'
        f'{indent}("assets/images/trinityox/pnx/pnx.png", "PrimeNodeX",\n'
        f'{indent} "L\u00f3gica, l\u00edder y arquitecto\\n'
        'Contacto directo \u00b7 siempre deja un plan", VERDE),\n'
        f'{indent}("assets/images/trinityox/xnx/xnx.png", "XentinelX",\n'
        f'{indent} "Visi\u00f3n y centinela\\n'
        'Vigilancia \u00b7 ingenier\u00eda social", MORADO),\n'
        f'{indent}("assets/images/trinityox/cpx/cpx.png", "CypherX",\n'
        f'{indent} "Defensa y guardi\u00e1n\\n'
        'Respuesta inmediata ante riesgo alto", ROJO),\n'
    )


# Etiqueta bajo la mini terminal. Se acepta GENESIS/GÉNESIS y
# uno o mas espacios alrededor de //; el resto del bloque exacto.
RE_GENESIS_BETA = re.compile(
    r'\n        ctk\.CTkLabel\(\n'
    r'            centro, text="(?:G\u00c9NESIS|GENESIS) +// +BETA",\n'
    r'            font=ctk\.CTkFont\(family="JetBrains Mono", size=10\), '
    r'text_color="#666666",\n'
    r'        \)\.pack\(pady=\(12, 0\)\)\n'
)
SIN_GENESIS_BETA = (
    '\n        # LOGIN-DESCRIPCIONES-V1 sin GENESIS // BETA:\n'
    '        # la version se declara solo al pie del login.\n'
)

NUEVAS = (
    'L\u00f3gica, l\u00edder y arquitecto',
    'Contacto directo \u00b7 siempre deja un plan',
    'Visi\u00f3n y centinela',
    'Vigilancia \u00b7 ingenier\u00eda social',
    'Defensa y guardi\u00e1n',
    'Respuesta inmediata ante riesgo alto',
)
VIEJAS = (
    'L\u00f3gica / decisiones',
    'Visi\u00f3n / an\u00e1lisis',
    'Defensa / seguridad',
    'Xentinel-PrimeX',
)
# El pie con la version debe seguir presente; se aceptan las
# variantes Alpha/Beta y anio simple o rango ya vistas en SCS.
RE_PIE_VERSION = re.compile(
    r'v0\.1\.0 (?:Alpha|Beta) Genesis\s+\u00b7\s+BigShadow Labs '
    r'\u00a9 2025(?:-2026)?'
)


def leer(rel):
    p = ROOT / rel
    if not p.is_file():
        raise SystemExit(
            f'[!!] Falta {rel} (ejecuta en la raiz de SCS). '
            'No se toco nada.')
    return p.read_text(encoding='utf-8')


def transformar(texto):
    if MARK in texto:
        return None
    n_desc = len(RE_DESCRIPCIONES.findall(texto))
    if n_desc != 1:
        raise SystemExit(
            f'[!!] Descripciones actuales del login aparecen '
            f'{n_desc} veces (esperado 1). No se toco nada. '
            'Manda --diagnostico.')
    n_beta = len(RE_GENESIS_BETA.findall(texto))
    if n_beta != 1:
        raise SystemExit(
            f'[!!] Etiqueta GENESIS // BETA aparece {n_beta} '
            'veces (esperado 1). No se toco nada. '
            'Manda --diagnostico.')
    if not RE_PIE_VERSION.search(texto):
        raise SystemExit(
            '[!!] No se encontro el pie con la version del login; '
            'no quito GENESIS // BETA sin confirmar que la '
            'version queda declarada. No se toco nada.')

    nuevo = RE_DESCRIPCIONES.sub(
        lambda m: descripciones_nuevas(m.group('indent')),
        texto, count=1)
    nuevo = RE_GENESIS_BETA.sub(lambda _m: SIN_GENESIS_BETA,
                                 nuevo, count=1)

    compile(nuevo, LOGIN, 'exec')
    if 'G\u00c9NESIS  //  BETA' in nuevo or 'GENESIS  //  BETA' in nuevo:
        raise SystemExit('[!!] Quedo GENESIS // BETA visible. No se toco nada.')
    for vieja in VIEJAS:
        if vieja in nuevo:
            raise SystemExit(
                f'[!!] Quedo la descripcion anterior: {vieja}. '
                'No se toco nada.')
    for exigido in NUEVAS + (MARK, '"XentinelX"'):
        if exigido not in nuevo:
            raise SystemExit(
                f'[!!] Falta {exigido} en el resultado. No se toco nada.')
    if not RE_PIE_VERSION.search(nuevo):
        raise SystemExit('[!!] Se perdio el pie con la version. No se toco nada.')
    return nuevo


def diagnostico():
    texto = leer(LOGIN)
    print('LOGIN-DESCRIPCIONES-V1 diagnostico (sin escribir)')
    print(' ya aplicado:', MARK in texto)
    print(' descripciones actuales:', len(RE_DESCRIPCIONES.findall(texto)))
    print(' etiqueta GENESIS // BETA:', len(RE_GENESIS_BETA.findall(texto)))
    print(' pie con version:', bool(RE_PIE_VERSION.search(texto)))
    for linea in texto.splitlines():
        if any(clave in linea for clave in (
                'L\u00f3gica /', 'Visi\u00f3n /', 'Defensa /',
                'G\u00c9NESIS', 'GENESIS  //', 'v0.1.0')):
            print(' linea real:', repr(linea.strip()))


def aplicar():
    texto = leer(LOGIN)
    nuevo = transformar(texto)
    if nuevo is None:
        print('Sin cambios: login descripciones ya aplicado.')
        return
    BACK.mkdir(parents=True, exist_ok=True)
    (BACK / 'login_frame.py').write_text(texto, encoding='utf-8')
    (BACK / 'manifiesto.json').write_text(
        json.dumps({'archivos': ARCHIVOS}, indent=2), encoding='utf-8')
    (ROOT / LOGIN).write_text(nuevo, encoding='utf-8')
    print('OK LOGIN-DESCRIPCIONES-V1 aplicado en', LOGIN)
    print('Descripciones segun README/web en dos lineas;')
    print('fuera GENESIS // BETA, version solo al pie.')
    print('Respaldo en', BACK, '(--revertir restaura el estado anterior)')


def revertir():
    origen = BACK / 'login_frame.py'
    if not origen.is_file():
        raise SystemExit('[!!] Sin respaldo en ' + str(BACK))
    shutil.copyfile(origen, ROOT / LOGIN)
    print('Revertido: login en estado anterior.')


if __name__ == '__main__':
    if '--diagnostico' in sys.argv:
        diagnostico()
    elif '--revertir' in sys.argv:
        revertir()
    else:
        aplicar()
