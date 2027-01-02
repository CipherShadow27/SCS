"""Lo que PNX aprende de este equipo: hallazgos que el operador dio por falso positivo."""
import json
import re
from datetime import datetime
from pathlib import Path

ARCHIVO = Path(__file__).resolve().parents[3] / "data" / "pnx_memoria.json"


def _firma(hallazgo):
    """(tema, elementos) sin cifras: un servicio nuevo sí vuelve a avisar."""
    texto = re.sub(r"^\[!+\]\s*", "", hallazgo).strip()
    tema, _, detalle = texto.partition(":")
    elementos = {p.split("=")[0] for p in re.split(r"[,\s]+", detalle) if "=" in p}
    if not elementos and detalle:
        elementos = {" ".join(re.sub(r"\d+(\.\d+)?", "#", detalle).split())}
    return re.sub(r"\d+(\.\d+)?", "#", tema), sorted(elementos)


def _leer():
    try:
        datos = json.loads(ARCHIVO.read_text(encoding="utf-8"))
        return {"pendientes": list(datos["pendientes"]), "acciones": list(datos["acciones"])}
    except (OSError, ValueError, KeyError, TypeError):
        return {"pendientes": [], "acciones": []}


def _guardar(datos):
    ARCHIVO.parent.mkdir(exist_ok=True)
    ARCHIVO.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def _coincide(item, hallazgo):
    tema, elementos = _firma(hallazgo)
    return item["tema"] == tema and set(elementos) <= set(item["elementos"])


def separar(hallazgos):
    """(nuevos, ya marcados por el operador)."""
    marcados = _leer()["pendientes"]
    nuevos, conocidos = [], []
    for h in hallazgos:
        (conocidos if any(_coincide(m, h) for m in marcados) else nuevos).append(h)
    return nuevos, conocidos


def registrar(accion, hallazgo, usuario):
    datos = _leer()
    datos["acciones"] = datos["acciones"][-199:] + [{
        "fecha": datetime.now().isoformat(timespec="seconds"), "usuario": usuario,
        "accion": accion, "hallazgo": hallazgo}]
    tema, elementos = _firma(hallazgo)
    if accion == "falso_positivo":
        datos["pendientes"].append({"tema": tema, "elementos": elementos, "texto": hallazgo})
    elif accion == "atender":
        datos["pendientes"] = [m for m in datos["pendientes"] if not _coincide(m, hallazgo)]
    _guardar(datos)


def pendientes():
    return [m["texto"] for m in _leer()["pendientes"]]
