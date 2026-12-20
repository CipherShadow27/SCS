#!/usr/bin/env python3
# SALUD-MANADA-PNX-V1 Codename: PLANWEAVER
# PrimeNodeX consolida salud de la manada: discos/SMART sin root,
# arranque e higiene. Solo lectura; nunca instala, borra ni eleva.
# SMART completo con pkexec vive separado en la UI y solo FIXER.
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
CHECKS = (
    ("discos", "Discos y SMART", "scs_pnx_disk_health.sh", 45),
    ("arranque", "Arranque y kernel", "scs_pnx_boot_doctor.sh", 30),
    ("higiene", "Higiene digital", "scs_pnx_cyber_hygiene.sh", 45),
)
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def run_check(key, title, filename, timeout):
    path = BASE / filename
    if not path.is_file():
        return {"clave": key, "titulo": title, "script": filename,
                "estado": "NO_VALIDADO", "codigo": None,
                "alertas": [f"{filename} no encontrado"],
                "plan": [], "salida": ""}
    env = dict(os.environ, SCS_APP="1")
    try:
        proc = subprocess.run(["bash", str(path)], capture_output=True,
                              text=True, timeout=timeout, env=env,
                              stdin=subprocess.DEVNULL)
        output = ANSI.sub("", proc.stdout + proc.stderr)
        code = proc.returncode
    except subprocess.TimeoutExpired:
        return {"clave": key, "titulo": title, "script": filename,
                "estado": "NO_VALIDADO", "codigo": None,
                "alertas": [f"{title}: tiempo agotado ({timeout} s)"],
                "plan": ["Ejecuta este chequeo solo desde PrimeNodeX."],
                "salida": ""}
    alerts, plan = [], []
    for line in output.splitlines():
        clean = line.strip()
        if clean.startswith("[!!]"):
            alerts.append(clean[4:].strip())
        elif clean.startswith("PASO "):
            plan.append(re.sub(r"^PASO \d+:\s*", "", clean))
    if code == 2:
        state = "ATENCION"
    elif code == 0:
        state = "OK"
    else:
        state = "NO_VALIDADO"
        if not alerts:
            alerts.append(f"{title}: terminó con código {code}")
    return {"clave": key, "titulo": title, "script": filename,
            "estado": state, "codigo": code,
            "alertas": list(dict.fromkeys(alerts)),
            "plan": list(dict.fromkeys(plan)), "salida": output.strip()}


def build():
    results = [run_check(*check) for check in CHECKS]
    alerts = list(dict.fromkeys(a for r in results for a in r["alertas"]))
    plan = list(dict.fromkeys(p for r in results for p in r["plan"]))
    attention = any(r["estado"] == "ATENCION" for r in results)
    not_validated = [r["titulo"] for r in results
                     if r["estado"] == "NO_VALIDADO"]
    if attention:
        state = "ATENCION"
    elif not_validated:
        state = "NO_VALIDADO"
    else:
        state = "OK"
    if not plan and state == "OK":
        plan = ["Mantener monitoreo pasivo; la manada está sana."]
    return {"modulo": "PrimeNodeX", "script": Path(__file__).name,
            "codename": "PLANWEAVER",
            "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
            "estado": state, "atencion": attention,
            "no_validados": not_validated, "alertas": alerts,
            "plan": plan, "detalle": results}


def main():
    data = build()
    if "--json" in sys.argv:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print("=== PrimeNodeX | Salud de la manada ===")
        for item in data["detalle"]:
            print(f"[{item['estado']}] {item['titulo']}")
            for alert in item["alertas"]:
                print(f"[!!] {alert}")
        print("--- PLAN PRIMENODEX ---")
        for index, step in enumerate(data["plan"], 1):
            print(f"PASO {index}: {step}")
        print("FIN: OK")
    return 2 if data["atencion"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
