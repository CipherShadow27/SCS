#!/usr/bin/env python3
"""Agrega al README de SCS la galería de capturas seguras.

Copia las 7 capturas revisadas (privacidad aplicada) a docs/screenshots/ e
inserta en README.md una galería marcada, en orden y con captions, sin
duplicar si se ejecuta más de una vez.

Uso, en la raíz del repositorio SCS:
    python3 aplicar_readme_screenshots_scs.py --diagnostico
    python3 aplicar_readme_screenshots_scs.py
    python3 aplicar_readme_screenshots_scs.py --revertir

Las capturas viajan en la carpeta screenshots/ junto a este parcheador
(en el zip). También se aceptan si ya están en docs/screenshots/, siempre
que su hash coincida con la versión segura: los originales sin censurar
se rechazan.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

MARCA = "readme-screenshots-scs"
INICIO = f"<!-- {MARCA}:inicio -->"
FIN = f"<!-- {MARCA}:fin -->"
RESPALDO = Path("/tmp/scs_readme_screenshots_respaldo")
DESTINO_REL = Path("docs/screenshots")

# (archivo, título, caption/alt, sha256 de la versión segura)
CAPTURAS = [
    ("01-genesis-alerta-tor.png", "Génesis — alerta Tor",
     "Génesis con CypherX en guardia y aviso de sesión Tor aislada.",
     "fbfefbe70a456c6f8bf165b9710b3f47767f6b55a25f141856f504d24c278fd6"),
    ("02-primenodex-plan-guiado.png", "PrimeNodeX — Plan Guiado",
     "PrimeNodeX traduce un hallazgo SMART a precaución y plan guiado sin forzar al operador.",
     "cd2bced154c38f544f8cb1a46768b719bcc8f5d418b7f45fd3d833af7cb3c79d"),
    ("03-xentinelx-intrusiones.png", "XentinelX — intrusiones",
     "XentinelX revisa dispositivos e intrusiones y deja el dictamen en su Deck.",
     "cb797c423149e20848a1b6c49e53bd83454e60546eb38d6dff27790d9985a731"),
    ("04-cypherx-auditoria.png", "CypherX — auditoría",
     "CypherX audita persistencia y arranque; Plan Guiado PrimeNodeX confirma que no hay pasos pendientes.",
     "0697ff1ca5fc43055fcdb254fa81dd73e6be6c90ece01804a95ce8fb5d7b90f4"),
    ("05-genesis-atajos-chat.png", "Chat — atajos del Deck",
     "Chat de la IA en guardia con atajos /clear, /historial, /ayuda y /cerrar.",
     "ec574679d3ee469bd89541d58294e83b7b459a0fd501ec6c2867d0ab834bd128"),
    ("06-kernel-roles-permisos.png", "KERNEL — roles y permisos",
     "KERNEL administra roles FIXER, RUNNER, VIGÍA y GHOST con permisos auditados.",
     "adef89e62ab81c6990b9033813907b41a63b2f524fbe774840c07e330dcabc29"),
    ("07-kernel-registro-eventos.png", "KERNEL — registro de eventos",
     "Registro estructurado de eventos por categoría y nivel dentro de KERNEL.",
     "5d9c3ec0cbe797e379468c491e9873b84d0712efb9c9aa562b22c70855ad7b11"),
]


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def es_png(ruta: Path) -> bool:
    try:
        with ruta.open("rb") as f:
            return f.read(8) == b"\x89PNG\r\n\x1a\n"
    except OSError:
        return False


def galeria() -> str:
    celdas = []
    for archivo, titulo, caption, _ in CAPTURAS:
        ruta = f"docs/screenshots/{archivo}"
        celdas.append(
            f'<td width="50%" valign="top">'
            f'<a href="{ruta}"><img src="{ruta}" alt="{caption}" width="100%"></a>'
            f"<br><strong>{titulo}.</strong> {caption}</td>"
        )
    filas = []
    for i in range(0, len(celdas), 2):
        par = celdas[i:i + 2]
        if len(par) == 1:
            par.append('<td width="50%"></td>')
        filas.append("<tr>\n" + "\n".join(par) + "\n</tr>")
    return (
        f"{INICIO}\n"
        "## Capturas\n\n"
        "SCS en una sola ventana: Génesis, las tres IA con su Plan Guiado "
        "PrimeNodeX y Deck, y KERNEL con roles y registro de eventos. "
        "Pulsa una captura para verla en tamaño completo.\n\n"
        "<table>\n" + "\n".join(filas) + "\n</table>\n"
        f"{FIN}\n"
    )


def localizar_fuentes(raiz: Path):
    """Devuelve {archivo: ruta_fuente} o lista de errores."""
    aqui = Path(__file__).resolve().parent
    candidatos = [
        aqui / "screenshots",
        raiz / "screenshots",
        raiz / DESTINO_REL,
        aqui / "screens_scs" / "repo",
    ]
    fuentes, errores = {}, []
    for archivo, _titulo, _caption, esperado in CAPTURAS:
        encontrada = None
        for carpeta in candidatos:
            ruta = carpeta / archivo
            if ruta.is_file():
                if es_png(ruta) and sha256(ruta) == esperado:
                    encontrada = ruta
                    break
                errores.append(
                    f"{ruta}: no coincide con la captura segura revisada "
                    "(hash distinto). No se suben originales sin censurar."
                )
                encontrada = None
                break
        if encontrada is None and not any(archivo in e for e in errores):
            errores.append(
                f"{archivo}: no encontrada. Deja la carpeta screenshots/ "
                "del zip junto al parcheador o las capturas en docs/screenshots/."
            )
        elif encontrada is not None:
            fuentes[archivo] = encontrada
    return fuentes, errores


def referencias_sueltas(texto: str):
    """Referencias a estas capturas fuera del bloque marcado."""
    sin_bloque = re.sub(
        re.escape(INICIO) + r".*?" + re.escape(FIN), "", texto, flags=re.S
    )
    return [a for a, *_ in CAPTURAS if a in sin_bloque]


def insertar(texto: str) -> str:
    bloque = galeria()
    if INICIO in texto and FIN in texto:
        return re.sub(
            re.escape(INICIO) + r".*?" + re.escape(FIN) + r"\n?",
            bloque, texto, count=1, flags=re.S,
        )
    # Tras la sección de interfaz de las IA si ya existe.
    marca_docs = "<!-- actualizacion-2026-12-21:fin -->"
    if marca_docs in texto:
        return texto.replace(marca_docs, marca_docs + "\n\n" + bloque, 1)
    # Antes de Instalación / Estado / Licencia, lo primero que aparezca.
    for encabezado in ("## Instalación", "## Estado del proyecto", "## Licencia"):
        if encabezado in texto:
            return texto.replace(encabezado, bloque + "\n" + encabezado, 1)
    sep = "" if texto.endswith("\n") else "\n"
    return texto + sep + "\n" + bloque


def plan(raiz: Path):
    readme = raiz / "README.md"
    if not readme.is_file():
        return None, ["No hay README.md aquí: ejecuta el parcheador en la raíz de SCS."]
    fuentes, errores = localizar_fuentes(raiz)
    if errores:
        return None, errores
    texto = readme.read_text(encoding="utf-8")
    sueltas = referencias_sueltas(texto)
    if sueltas:
        return None, [
            "El README ya referencia estas capturas fuera de la galería: "
            + ", ".join(sueltas)
            + ". Retira esas referencias primero para no duplicar; no se tocó nada."
        ]
    nuevo = insertar(texto)
    destino = raiz / DESTINO_REL
    copias = []
    for archivo, *_ in CAPTURAS:
        destino_archivo = destino / archivo
        if destino_archivo.is_file() and sha256(destino_archivo) == dict(
            (a, h) for a, _t, _c, h in CAPTURAS
        )[archivo]:
            copias.append((archivo, "ya está (segura)"))
        elif destino_archivo.is_file():
            copias.append((archivo, "se reemplaza por la segura (con respaldo)"))
        else:
            copias.append((archivo, "se copia"))
    return {
        "readme": readme, "texto": texto, "nuevo": nuevo,
        "fuentes": fuentes, "destino": destino, "copias": copias,
        "readme_cambia": nuevo != texto,
    }, []


def respaldar(p) -> dict:
    if RESPALDO.exists():
        shutil.rmtree(RESPALDO)
    (RESPALDO / "screenshots").mkdir(parents=True)
    shutil.copy2(p["readme"], RESPALDO / "README.md")
    manifiesto = {"readme": True, "existentes": [], "nuevas": [],
                  "destino_existia": p["destino"].is_dir()}
    for archivo, *_ in CAPTURAS:
        actual = p["destino"] / archivo
        if actual.is_file():
            shutil.copy2(actual, RESPALDO / "screenshots" / archivo)
            manifiesto["existentes"].append(archivo)
        else:
            manifiesto["nuevas"].append(archivo)
    (RESPALDO / "manifiesto.json").write_text(
        json.dumps(manifiesto, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifiesto


def aplicar(raiz: Path, diagnostico: bool) -> int:
    p, errores = plan(raiz)
    if errores:
        for e in errores:
            print(f"[!!] {e}")
        return 1
    print("Galería README — capturas seguras en docs/screenshots/")
    for archivo, estado in p["copias"]:
        print(f"  {archivo}: {estado}")
    print("  README.md:", "se inserta/actualiza la galería marcada"
          if p["readme_cambia"] else "galería ya presente y al día")
    if diagnostico:
        print("Diagnóstico: no se escribió nada.")
        return 0
    if not p["readme_cambia"] and all(
        estado.startswith("ya está") for _a, estado in p["copias"]
    ):
        print("Sin cambios.")
        return 0
    manifiesto = respaldar(p)
    try:
        p["destino"].mkdir(parents=True, exist_ok=True)
        for archivo, *_ in CAPTURAS:
            origen = p["fuentes"][archivo]
            destino_archivo = p["destino"] / archivo
            if origen.resolve() != destino_archivo.resolve():
                temporal = destino_archivo.with_suffix(".png.tmp")
                shutil.copy2(origen, temporal)
                os.replace(temporal, destino_archivo)
        if p["readme_cambia"]:
            temporal = p["readme"].with_suffix(".md.tmp")
            temporal.write_text(p["nuevo"], encoding="utf-8")
            os.replace(temporal, p["readme"])
    except Exception as exc:  # todo-o-nada: volver al respaldo
        print(f"[!!] Error aplicando ({exc}); restaurando respaldo.")
        revertir(raiz, silencioso=True)
        return 1
    # Verificación final: hashes seguros y una sola galería.
    texto = p["readme"].read_text(encoding="utf-8")
    ok = texto.count(INICIO) == 1 and texto.count(FIN) == 1 and all(
        sha256(p["destino"] / a) == h for a, _t, _c, h in CAPTURAS
    ) and not referencias_sueltas(texto)
    if not ok:
        print("[!!] Verificación falló; restaurando respaldo.")
        revertir(raiz, silencioso=True)
        return 1
    print(f"Aplicado. Respaldo en {RESPALDO} (--revertir para deshacer).")
    print("Siguiente: git status --short y revisa que entren README.md "
          "y docs/screenshots/*.png (sin .env, db/ ni logs).")
    return 0


def revertir(raiz: Path, silencioso: bool = False) -> int:
    manifiesto_ruta = RESPALDO / "manifiesto.json"
    if not manifiesto_ruta.is_file():
        print("[!!] No hay respaldo que revertir.")
        return 1
    manifiesto = json.loads(manifiesto_ruta.read_text(encoding="utf-8"))
    destino = raiz / DESTINO_REL
    shutil.copy2(RESPALDO / "README.md", raiz / "README.md")
    for archivo in manifiesto["existentes"]:
        destino.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RESPALDO / "screenshots" / archivo, destino / archivo)
    for archivo in manifiesto["nuevas"]:
        (destino / archivo).unlink(missing_ok=True)
    if not manifiesto["destino_existia"] and destino.is_dir() \
            and not any(destino.iterdir()):
        destino.rmdir()
    if not silencioso:
        print("Revertido: README y docs/screenshots/ como estaban.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--diagnostico", action="store_true",
                    help="muestra el plan sin escribir nada")
    ap.add_argument("--revertir", action="store_true",
                    help="restaura el respaldo de la última aplicación")
    args = ap.parse_args()
    raiz = Path.cwd()
    if args.revertir:
        return revertir(raiz)
    return aplicar(raiz, args.diagnostico)


if __name__ == "__main__":
    sys.exit(main())
