# PNX-LAYOUT-PERSISTENCIA-V1
"""Expediente de seguimiento IA+plan+paso+usuario, local y redactado.

Un solo expediente: plan, pasos y chat ligados a IA duena + plan +
paso + usuario de sesion. Se guarda en data/expedientes/ (dir 700,
archivos 600, fuera de git), redactado desde el nacimiento: nunca
IP publica, rutas personales ni secretos en claro. Reanudar tras
reiniciar SCS: el plan en curso y sus hilos siguen ahi.
"""
import hashlib, json, os, re
from datetime import datetime
from pathlib import Path

def _root():
    here=Path(__file__).resolve()
    for b in [here.parent,*here.parents,Path.cwd()]:
        if (b/"main.py").is_file(): return b
    return Path.cwd()

def redactar(texto):
    t0=re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b","[ip]",str(texto or ""))
    t0=re.sub(r"\b(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}\b","[ip]",t0)
    try:
        from TrinityOX.pnx.core.pnx_bridge import redact
        return redact(t0)
    except Exception:
        t=t0
        t=re.sub(r"(?i)(token|password|passwd|secret|api[_-]?key|clave)\s*[:=]\s*\S+",r"\1=[redactado]",t)
        t=re.sub(r"(?<![\w])/(?:home|Users|tmp|var|etc|opt|usr)/[^\s)]*","[ruta]",t)
        return t

def _seguro(s):
    return re.sub(r"[^A-Za-z0-9_.-]+","_",str(s or "general"))[:80] or "general"

class Expediente:
    """Llave: usuario + ia + plan + paso. Sin sesion no hay expediente."""
    def __init__(self, usuario, ia="pnx", plan="chat_libre", paso="general", base=None):
        if not usuario: raise ValueError("Sin sesion no hay expediente")
        self.usuario=_seguro(usuario); self.ia=_seguro(ia)
        self.plan=_seguro(plan); self.paso=_seguro(paso)
        raiz=Path(base) if base else _root()/"data"/"expedientes"
        self.dir=raiz/self.usuario/self.ia
        self.dir.mkdir(parents=True,exist_ok=True)
        try: os.chmod(raiz,0o700); os.chmod(self.dir.parent,0o700); os.chmod(self.dir,0o700)
        except Exception: pass
        self.ruta=self.dir/("%s__%s.jsonl"%(self.plan,self.paso))
        self.ruta_plan=self.dir/("%s__plan.json"%self.plan)

    def guardar_mensaje(self, autor, texto):
        reg={"ts":datetime.now().isoformat(timespec="seconds"),
             "usuario":self.usuario,"ia":self.ia,"plan":self.plan,
             "paso":self.paso,"autor":str(autor),
             "texto":redactar(texto)[:4000]}
        with self.ruta.open("a",encoding="utf-8") as f:
            f.write(json.dumps(reg,ensure_ascii=False)+"\n")
        os.chmod(self.ruta,0o600)
        return reg

    def historial(self):
        if not self.ruta.is_file(): return []
        out=[]
        for linea in self.ruta.read_text(encoding="utf-8",errors="ignore").splitlines():
            try: out.append(json.loads(linea))
            except Exception: continue
        return out

    def guardar_plan(self, datos, paso_actual=0):
        limpio=json.loads(json.dumps(datos,default=str))
        limpio={"datos":limpio,"paso_actual":int(paso_actual),
                "guardado":datetime.now().isoformat(timespec="seconds")}
        texto=redactar(json.dumps(limpio,ensure_ascii=False))
        tmp=self.ruta_plan.with_suffix(".tmp")
        tmp.write_text(texto,encoding="utf-8"); os.chmod(tmp,0o600)
        tmp.replace(self.ruta_plan); os.chmod(self.ruta_plan,0o600)
        return True

    def cargar_plan(self):
        if not self.ruta_plan.is_file(): return None
        try: return json.loads(self.ruta_plan.read_text(encoding="utf-8"))
        except Exception: return None

    def borrar(self):
        """Borrado real del hilo de este paso (UI pide doble confirmacion)."""
        borrados=0
        if self.ruta.is_file(): self.ruta.unlink(); borrados+=1
        return borrados

def historial_usuario(usuario, ia="pnx", base=None):
    raiz=(Path(base) if base else _root()/"data"/"expedientes")/_seguro(usuario)/_seguro(ia)
    if not raiz.is_dir(): return []
    out=[]
    for p in sorted(raiz.glob("*.jsonl")):
        plan,_,paso=p.stem.partition("__")
        out.append({"plan":plan,"paso":paso,"ruta":str(p),
                    "modificado":datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds")})
    return out

def plan_id(datos):
    """Id estable del plan por sus pasos: reanudar el mismo, no otro."""
    base=json.dumps([p.get("titulo","") for p in (datos or {}).get("checklist",[])],ensure_ascii=False)
    return "plan-"+hashlib.sha256(base.encode()).hexdigest()[:10]
