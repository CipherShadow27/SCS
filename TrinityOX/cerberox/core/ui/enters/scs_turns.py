
from datetime import datetime

PALETA = {
    "pnx": {"nombre": "PrimeNodeX", "activo": "#4DFF88", "reposo": "#10B981", "fondo": "#0B1D16", "hover": "#00CC00"},
    "xnx": {"nombre": "XentinelX", "activo": "#C86BFF", "reposo": "#8B5CF6", "fondo": "#170F2B", "hover": "#A64DFF"},
    "cpx": {"nombre": "CypherX", "activo": "#E61938", "reposo": "#EF4444", "fondo": "#210B0B", "hover": "#D92C22"},
}

NEUTROS = {
    "fondo": "#070709", "panel": "#0C0D12", "texto": "#E8E8E8",
    "gris": "#94A3B8", "ambar": "#FFB020", "cian_cerberus": "#00F0FF",
}

COLORES_AGENTES = {v["nombre"]: v["activo"] for v in PALETA.values()}

def get_shift_info(forced_shift: str | None = None) -> tuple[str, str, str]:
    if forced_shift == "MANANA":
        return "MAÑANA (06-12)", "PrimeNodeX", PALETA["pnx"]["activo"]
    if forced_shift == "TARDE":
        return "TARDE (12-19)", "XentinelX", PALETA["xnx"]["activo"]
    if forced_shift == "NOCHE":
        return "NOCHE (19-06)", "CypherX", PALETA["cpx"]["activo"]

    hora = datetime.now().hour
    if 6 <= hora < 12:
        return "MAÑANA (06-12)", "PrimeNodeX", PALETA["pnx"]["activo"]
    if 12 <= hora < 19:
        return "TARDE (12-19)", "XentinelX", PALETA["xnx"]["activo"]
    return "NOCHE (19-06)", "CypherX", PALETA["cpx"]["activo"]
