# TRINITY-SCRIPTS-V1
"""Catalogo y ejecutor seguro de auditorias XNX/CPX.

La salida tecnica se muestra en terminal; PrimeNodeX resume en
lenguaje humano con reglas locales. Nunca se inyecta salida cruda
en un prompt ni se manda a la nube.
"""
import ipaddress, os, re, subprocess, sys
from pathlib import Path

BUNDLES={
 "xnx_audit":("XentinelX","modules.run",[
  ("scs_xnx_check_exposure.sh","TrinityOX/xnx/neural_net/scs_xnx_check_exposure.sh","SURFACE"),
  ("scs_xnx_dns_leak.sh","TrinityOX/xnx/neural_net/scs_xnx_dns_leak.sh","DNSWATCH"),
  ("scs_xnx_hygiene_audit.sh","TrinityOX/xnx/neural_net/scs_xnx_hygiene_audit.sh","USBWARD")]),
 "cpx_audit":("CypherX","modules.run",[
  ("scs_cpx_audit_privileges.sh","TrinityOX/cpx/scs_cpx_audit_privileges.sh","KEYHOLDER"),
  ("scs_cpx_beacon_watch.sh","TrinityOX/cpx/scs_cpx_beacon_watch.sh","BEACONWATCH"),
  ("scs_cpx_hardening_audit.sh","TrinityOX/cpx/scs_cpx_hardening_audit.sh","AEGIS"),
  ("scs_cpx_persistence_watch.sh","TrinityOX/cpx/scs_cpx_persistence_watch.sh","ROOTWATCH")]),
 "cpx_malware":("CypherX","modules.run",[
  ("scs_cpx_malware_scan.sh","TrinityOX/cpx/scs_cpx_malware_scan.sh","PURGEWATCH")]),
}
LAB={
 "scs_xnx_command_auditor.sh":("COMMANDWARD","lab.execute"),
 "scs_xnx_social_engineering.sh":("MINDWARD","lab.execute"),
 "scs_xnx_audit_url.sh":("LINKWARD","lab.execute"),
 "scs_xnx_inspect_payload.sh":("PAYLOADWARD","lab.execute"),
 "scs_xnx_osint_surface.sh":("SURFACE LAB","lab.execute"),
}
QUARANTINE=("scs_contain_threat_cypherx.sh","scs_sensor_onion_xentinelx.py",
 "scs_check_cpu_xentinelx.sh","scs_check_ram_xentinelx.sh",
 "scs_check_intrusions_xentinelx.sh")

def root_of(start=None):
    here=Path(start or __file__).resolve()
    for base in [here.parent,*here.parents,Path.cwd()]:
        if (base/"main.py").is_file(): return base
    return Path.cwd()

def allowed(bundle,permissions):
    item=BUNDLES.get(bundle)
    if not item: return False
    keys=permissions.keys() if isinstance(permissions,dict) else permissions
    return item[1] in set(keys or ())

def redact(text):
    def repl(m):
        ip=m.group(0)
        try:
            obj=ipaddress.ip_address(ip)
            if obj.is_private or obj.is_loopback or obj.is_link_local: return ip
        except Exception: return ip
        p=ip.split('.'); return f"{p[0]}.•••.•••.{p[-1]}"
    text=re.sub(r'\b(?:\d{1,3}\.){3}\d{1,3}\b',repl,str(text))
    text=re.sub(r'\b(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}\b',lambda m: m.group(0).split(':')[0]+':•••:•••',text)  # IA-COLECTIVA-V2 IPv6
    text=re.sub(r'(?i)(token|password|passwd|secret|api[_-]?key)\s*[:=]\s*\S+',r'\1=[redactado]',text)
    return ''.join(c for c in text if ord(c)<=0xFFFF and ord(c)!=0xFE0F)

def classify(lines,code):
    # AUDITORIA-SOMBRA-V1: contrato scs.result/1.
    joined="\n".join(lines)
    if code in (10,2) or "FIN: ATENCIÓN" in joined or "FIN: ATENCION" in joined:
        return "atencion"
    if code in (20,21,22) or "NO VALIDADO" in joined or "FIN: NO INSTALADO" in joined:
        return "no_validado"
    if code != 0: return "error"
    return "ok"

def pnx_summary(ia,results):
    att=[r for r in results if r["estado"]=="atencion"]
    err=[r for r in results if r["estado"]=="error"]
    nv=[r for r in results if r["estado"]=="no_validado"]
    out=["",f"=== PrimeNodeX | Resumen humano de {ia} ==="]
    if err:
        out.append(f"[!!] {len(err)} chequeo(s) no terminaron bien. No finjo un dictamen: revisa el detalle tecnico arriba.")
    elif att:
        out.append(f"[!!] {ia} encontro {len(att)} punto(s) para atender. Respira: no significa intrusion confirmada, significa revisar con calma.")
        for r in att[:4]:
            first=next((x for x in r["hallazgos"] if x),r["nombre"])
            out.append(f"  - {r['codename']}: {redact(first)[:180]}")
    else:
        out.append(f"[OK] {ia} no marco atencion en esta pasada.")
    if nv:
        out.append(f"[..] {len(nv)} chequeo(s) quedaron NO VALIDADO por herramienta o dato ausente; no cuentan como sano ni como peligro.")
    out.append("--- PLAN PRIMENODEX ---")
    if att or err:
        out.append("PASO 1: Revisa primero el hallazgo marcado [!!] en la terminal.")
        out.append("PASO 2: Si no reconoces proceso, USB, cuenta o persistencia, no lo borres a ciegas; guarda evidencia y pide dictamen CPX.")
        out.append("PASO 3: Repite la auditoria despues del ajuste para confirmar que bajo la atencion.")
    elif nv:
        out.append("PASO 1: Instala solo la herramienta faltante indicada, desde repositorio oficial.")
        out.append("PASO 2: Repite la auditoria para cerrar el NO VALIDADO.")
    else:
        out.append("Sin accion urgente. Mantener actualizaciones, copias y contrasenas unicas.")
    out.append("FIN: ATENCIÓN" if att or err else "FIN: OK")
    return out

def run_bundle(bundle,root=None,emit=None,timeout=180,runner=subprocess.run):
    emit=emit or (lambda line:None)
    if bundle not in BUNDLES:
        return {"estado":"error","resultados":[],"resumen":pnx_summary("Trinity",[{"estado":"error","nombre":bundle,"codename":"?","hallazgos":[]}])}
    ia,perm,scripts=BUNDLES[bundle]; base=root_of(root); results=[]
    try:
        from core.registro import registro_eventos as reg
    except Exception: reg=None
    for name,rel,codename in scripts:
        path=base/rel; lines=[]
        etiquetas={"scs_xnx_check_exposure.sh":"Auditoría · Exposición","scs_xnx_dns_leak.sh":"Auditoría · DNS","scs_xnx_hygiene_audit.sh":"Auditoría · Higiene"}
        emit(f"> Ejecutando {etiquetas.get(name,codename)} ...")
        if reg:
            try: reg.script(name,"inicio",ia="xnx" if ia=="XentinelX" else "cpx")
            except Exception: pass
        if not path.is_file():
            lines=[f"[!!] NO VALIDADO: {name} no encontrado"]; code=3
        else:
            env=dict(os.environ,SCS_APP="1",SCS_ALLOW_IPINFO="0",SCS_BASELINE_WRITE="0")
            try:
                proc=runner(["bash",str(path)],capture_output=True,text=True,
                            timeout=timeout,stdin=subprocess.DEVNULL,env=env)
                lines=(proc.stdout+"\n"+proc.stderr).splitlines(); code=proc.returncode
            except subprocess.TimeoutExpired:
                lines=["[!!] Tiempo agotado; chequeo detenido."]; code=124
            except Exception as exc:
                lines=[f"[!!] NO VALIDADO: {type(exc).__name__}"]; code=3
        clean=[redact(x) for x in lines if x.strip()]
        for line in clean: emit(line)
        estado=classify(clean,code)
        hallazgos=[x for x in clean if "[!!]" in x or "NO VALIDADO" in x][:5]
        results.append({"nombre":name,"codename":codename,"estado":estado,
                        "codigo":code,"hallazgos":hallazgos})
        if reg:
            try: reg.script(name,"atencion" if estado=="atencion" else "fin" if estado in ("ok","no_validado") else "error",ia="xnx" if ia=="XentinelX" else "cpx")
            except Exception: pass
    resumen=pnx_summary(ia,results)
    for line in resumen: emit(line)
    estado=("error" if any(r["estado"]=="error" for r in results) else
            "atencion" if any(r["estado"]=="atencion" for r in results) else
            "no_validado" if any(r["estado"]=="no_validado" for r in results) else "ok")
    return {"estado":estado,"resultados":results,"resumen":resumen}
