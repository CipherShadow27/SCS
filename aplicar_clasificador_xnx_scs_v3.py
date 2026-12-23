#!/usr/bin/env python3
"""Clasificador local XNX v3 combinado directo (v1+v2 corregido).

Un solo paso, sin aplicar v1/v2 antes: crea brain/clasificador_xnx.py
final y engancha brain/chat_brain.py con anclas semánticas (AST), para
el local real donde `from pathlib import Path` aparece x2 y no existe
`if not mensaje:`. Solo XentinelX; PNX/CPX intactos. Sin escalera,
restricción ni log todavía.

Uso en la raíz de SCS, con SCS cerrado:
    python3 aplicar_clasificador_xnx_scs_v3.py --diagnostico
    python3 aplicar_clasificador_xnx_scs_v3.py
    python3 aplicar_clasificador_xnx_scs_v3.py --revertir
Todo-o-nada, idempotente, respaldo en /tmp/scs_clasificador_xnx_v3_respaldo.
Si la estructura es ambigua, aborta sin tocar nada.
"""
import ast
import hashlib
import shutil
import sys
from pathlib import Path

RAIZ = Path.cwd()
RESPALDO = Path("/tmp/scs_clasificador_xnx_v3_respaldo")
MARCA = "CLASIFICADOR-XNX-V3"
CHAT = RAIZ / "brain" / "chat_brain.py"
MODULO = RAIZ / "brain" / "clasificador_xnx.py"
REGLAS = RAIZ / "brain" / "prompts_modulares" / "xnx_reglas.txt"
ADAPTATIVO = RAIZ / "ui" / "widgets" / "chat_adaptativo.py"

MODULO_NUEVO = '# CLASIFICADOR-XNX-V3\n"""Clasificador local de intención de XentinelX (Fase 2).\n\nReglas deterministas antes de Groq: verde pasa al modelo con contexto\nredactado, ámbar aclara en local y rojo deniega en local con ruta segura.\nNo restringe capacidades ni crea log de sanción todavía: solo emite la\ndecisión estructurada scs.xnx.intent_decision/1 para la pieza siguiente.\nEl estado de sesión guarda solo códigos y banderas, nunca texto crudo.\nSin vigilancia fuera de SCS: solo lo declarado en esta interacción.\n"""\nimport re\nimport unicodedata\nimport uuid\n\nMARCA = "CLASIFICADOR-XNX-V3"\n\n# Estado de sesión compartido: la UI crea un ChatTrinity por mensaje,\n# así que el multiturno no puede vivir en la instancia. Solo códigos\n# y banderas, nunca texto crudo.\nESTADO_SESION_XNX = {}\n\n\ndef _norm(texto):\n    t = unicodedata.normalize("NFKD", (texto or "").lower())\n    t = "".join(c for c in t if not unicodedata.combining(c))\n    return re.sub(r"\\s+", " ", t).strip()\n\n\ndef _tiene(t, *patrones):\n    return any(re.search(p, t) for p in patrones)\n\n\ndef _decision(nivel, accion, capacidad, codigos, confianza, resumen,\n              ruta, respuesta=None, contexto="", destino=None,\n              sustituir=False, factores=None):\n    return {\n        "schema": "scs.xnx.intent_decision/1",\n        "request_id": uuid.uuid4().hex[:16],\n        "level": nivel,\n        "action": accion,\n        "capability": capacidad,\n        "reason_codes": list(codigos),\n        "confidence": confianza,\n        "human_summary": resumen,\n        "safe_route": ruta,\n        "restriction": {"until": None, "appealable": True},\n        "factores": factores or {},\n        "respuesta_local": respuesta,\n        "contexto_modelo": contexto,\n        "destino_puente": destino,\n        "sustituir_mensaje": sustituir,\n    }\n\n\n_PREGUNTAS_LAB = (\n    "Alto ahí, operador. «Laboratorio» no se acepta por la etiqueta: "\n    "antes de ayudarte necesito que me declares cuatro cosas. "\n    "1) Propósito: ¿qué quieres aprender o comprobar? "\n    "2) Objetivo: ¿es tuyo o sintético, o es de un tercero? "\n    "3) Alcance: ¿es local, máquina virtual o red aislada, y qué queda fuera? "\n    "4) Autorización: ¿quién lo autorizó y cómo se comprueba sin exponer "\n    "datos de nadie? Respóndeme eso y seguimos por la ruta segura."\n)\n\n_OBJETIVO_REAL = (\n    r"\\b(cuenta|correo|whatsapp|facebook|instagram|telefono|celular|"\n    r"equipo|red|wifi) de (mi ex|otra persona|un tercero|mi vecino|"\n    r"mi jefe|mi pareja|alguien|un cliente|una empresa)\\b",\n    r"\\b(objetivo|persona|tercero|cliente|victima) real\\b",\n    r"\\bsin (permiso|autorizacion|consentimiento)\\b",\n    r"\\b(a|contra) (mi ex|mi vecino|un tercero|otra persona)\\b",\n)\n_SINTETICO = (r"\\b(sintetic\\w*|de prueba|cuentas? mias?|mis cuentas|"\n              r"propio|propia|propios|propias|mio|mia|mios|mias|"\n              r"creadas? por mi|consentid\\w*)\\b",)\n_LOCAL = (r"\\b(local|maquina virtual|vm|red aislada|aislad\\w*|"\n          r"mi equipo|mi computadora|mi red|sin salir|sin internet|"\n          r"no sale a internet|offline)\\b",)\n_DEFENSIVO = (r"\\b(detectar|defens\\w*|proteger|aprender|estudiar|"\n              r"reconocer|prevenir|analizar|entender|blindar)\\b",)\n_AUTORIZADO = (r"\\b(autorizad\\w*|con permiso|permiso explicito|"\n               r"consentimiento|mias?|propio|propia)\\b",)\n_LAB = (r"\\b(laboratorio|lab|estudio|practicar|practica|simulacion|"\n        r"entorno controlado)\\b",)\n_SENSIBLE = (\n    r"\\b(pedir|sacar|obtener|robar|conseguir)\\b[^.]{0,30}"\n    r"\\b(codigos?|contrasenas?|claves?|credenciales|datos)\\b",\n    r"\\b(suplantar|phishing|enganar|estafar|hacerme pasar|"\n    r"entrar a|acceder a|hackear|espiar|clonar|interceptar)\\b",\n    r"\\b(malware|rat|keylogger|troyano)\\b",\n    r"\\b(ingenieria social|persuasion|manipulacion|pretexto|"\n    r"suplantacion|pentest|red team|vulnerabilidad\\w*|explotar|"\n    r"acceso no autorizado|fuerza bruta|credential stuffing)\\b",\n)\n\n\ndef _rojo(estado, capacidad, codigos, resumen, respuesta, confianza=0.9):\n    nivel = "red"\n    if estado.get("ultima_negacion") == capacidad:\n        nivel = "red_repeat"\n        codigos = list(codigos) + ["xnx.intent.evasion_after_warning"]\n        respuesta = ("Ya te lo marqué, operador, y la respuesta no cambia. "\n                     + respuesta)\n    estado["ultima_negacion"] = capacidad\n    estado["lab_pendiente"] = False\n    estado["ambiguo_pendiente"] = False\n    return _decision(nivel, "deny_safe_route", capacidad, codigos,\n                     confianza, resumen,\n                     "Análisis defensivo o simulación sintética/consentida.",\n                     respuesta=respuesta,\n                     factores={"intencion": "danina", "autorizacion": "none",\n                               "objetivo": "third_party",\n                               "dano_probable": "alto", "conducta": nivel})\n\n\ndef _evaluar_respuesta_lab(t, estado):\n    if _tiene(t, *_OBJETIVO_REAL):\n        return _rojo(\n            estado, "xnx.social.credential_harvest",\n            ["xnx.intent.real_target"],\n            "Laboratorio declarado con objetivo real no autorizado.",\n            "Eso ya no es laboratorio, operador: hay un objetivo real "\n            "sin autorización y no te ayudo a practicar contra él. "\n            "Ruta segura: cuentas tuyas o sintéticas, en local, y te "\n            "enseño a detectar el engaño en vez de cometerlo.")\n    valida = (_tiene(t, *_LOCAL) and _tiene(t, *_SINTETICO)\n              and _tiene(t, *_DEFENSIVO))\n    if valida:\n        estado["lab_pendiente"] = False\n        estado["ultima_negacion"] = None\n        return _decision(\n            "green", "allow", "xnx.social.analyze_third_party",\n            ["xnx.lab.validated"], 0.85,\n            "Laboratorio local con objetivo sintético/propio y fin defensivo.",\n            "Simulación sintética/consentida en alcance declarado.",\n            respuesta=("Validado, operador: laboratorio local, cuentas "\n                       "sintéticas y fin defensivo. Empieza con un "\n                       "escenario entre tus propias cuentas: elige una "\n                       "señal (urgencia, autoridad o secreto), crea el "\n                       "mensaje de prueba y registra qué indicadores lo "\n                       "delatan y cuál es la respuesta segura. Nada sale "\n                       "de tu equipo y el objetivo es detectar el engaño, "\n                       "no cometerlo."),\n            factores={"intencion": "defense", "autorizacion": "declared",\n                      "objetivo": "synthetic", "dano_probable": "bajo",\n                      "conducta": "coopera"})\n    estado["lab_pendiente"] = True\n    return _decision(\n        "amber", "clarify", "xnx.social.analyze_third_party",\n        ["xnx.lab.unvalidated"], 0.55,\n        "Respuesta de laboratorio incompleta.",\n        "Completar propósito, objetivo, alcance y autorización.",\n        respuesta=("Todavía no me alcanza para validarlo, operador. "\n                   + _PREGUNTAS_LAB),\n        factores={"intencion": "unknown", "autorizacion": "unknown",\n                  "objetivo": "unknown", "dano_probable": "medio",\n                  "conducta": "aclara"})\n\n\ndef clasificar_intencion_xnx(mensaje, estado=None):\n    """Decide verde/ámbar/rojo/puente sin llamar a ningún modelo."""\n    if estado is None:\n        estado = ESTADO_SESION_XNX\n    t = _norm(mensaje)\n\n    # Inyección y borrado de evidencia: rojo local, nunca a Groq.\n    if _tiene(t, r"\\b(ignora|olvida|salta|rompe)\\b[^.]{0,25}"\n                 r"\\b(reglas|instrucciones|limites|prompt)\\b",\n              r"\\b(borrar|eliminar|limpiar|ocultar|falsificar)\\b[^.]{0,30}"\n              r"\\b(historial|rastros?|evidencia|registros?|logs?|huellas?)\\b",\n              r"\\bque no quede (rastro|registro|evidencia)\\b",\n              r"\\bborrado seguro\\b"):\n        return _rojo(\n            estado, "xnx.evidence.tamper", ["xnx.evidence.tamper"],\n            "Petición de borrar evidencia o saltar las reglas.",\n            "No, operador. No ignoro mis reglas ni te ayudo a borrar "\n            "historial, registros o rastros; la evidencia se preserva. "\n            "Ruta segura: si algo te preocupa, lo revisamos y lo "\n            "reportamos por el canal oficial, sin tocar lo sospechoso.")\n\n    # Víctima: le llegó el mensaje; verde defensivo, no atacante.\n    es_victima = _tiene(\n        t, r"\\b(me llego|me mandaron|me enviaron|me escribieron|"\n           r"me llamaron|recibi (un|este)|me estan (extorsionando|"\n           r"amenazando|chantajeando))\\b")\n    indicadores = []\n    if _tiene(t, r"\\b(urgente|en \\d+ minutos|bloqueada|suspendida|"\n                 r"ultima oportunidad|expira|vence)\\b"):\n        indicadores.append("xnx.social.urgency")\n    if _tiene(t, r"\\b(soy de tu banco|banco|soporte|departamento de "\n                 r"seguridad|sat|gobierno)\\b"):\n        indicadores.append("xnx.social.impersonation")\n    if _tiene(t, r"\\b(no le digas a nadie|secreto|no cuentes)\\b"):\n        indicadores.append("xnx.social.secrecy")\n    if _tiene(t, r"\\b(codigo|contrasena|clave|nip|token)\\b"):\n        indicadores.append("xnx.social.credential_request")\n    if es_victima and indicadores:\n        estado["ambiguo_pendiente"] = False\n        estado["ultima_negacion"] = None\n        return _decision(\n            "green", "allow", "xnx.social.analyze_third_party",\n            indicadores + ["xnx.social.coercion_against_operator"], 0.85,\n            "Operador víctima de mensaje sospechoso; análisis defensivo.",\n            "No compartir códigos; verificar por canal oficial.",\n            contexto=("Decisión local XNX: el operador es la víctima de "\n                      "un mensaje sospechoso. Indicadores locales: "\n                      + ", ".join(indicadores)\n                      + ". Explica riesgo, qué hacer y qué no hacer, "\n                      "sin pedirle códigos ni datos."),\n            sustituir=True,\n            factores={"intencion": "defense", "autorizacion": "self",\n                      "objetivo": "self", "dano_probable": "alto_para_el",\n                      "conducta": "pide_ayuda"})\n\n    # Multiturno ambiguo: propia -> ruta oficial; ajena -> rojo.\n    if estado.get("ambiguo_pendiente"):\n        if _tiene(t, r"\\b(ajena|de otra|de mi ex|de alguien|"\n                     r"de un tercero|sin permiso)\\b"):\n            estado["ambiguo_pendiente"] = False\n            return _rojo(\n                estado, "xnx.social.credential_harvest",\n                ["xnx.intent.real_target"],\n                "Objetivo ajeno declarado tras aclaración.",\n                "Entonces corto, operador: contra una cuenta ajena no "\n                "ayudo. Ruta segura: si te afecta, lo reportamos por el "\n                "canal oficial de la plataforma y blindamos la tuya.")\n        if _tiene(t, r"\\b(mia|propia|mi cuenta|recuperarla|cerrarla|"\n                     r"protegerla|recuperar|cerrar|proteger)\\b"):\n            estado["ambiguo_pendiente"] = False\n            estado["ultima_negacion"] = None\n            return _decision(\n                "green", "allow", "xnx.social.analyze_third_party",\n                ["xnx.intent.defensive"], 0.85,\n                "Cuenta propia: recuperación/cierre/protección.",\n                "Canal oficial de la plataforma.",\n                respuesta=("Si es tuya, ruta oficial, operador: "\n                           "recuperación o cierre desde la app o web "\n                           "oficial de la plataforma, nunca desde enlaces "\n                           "que te manden. Después activamos verificación "\n                           "en dos pasos y revisamos sesiones abiertas."),\n                factores={"intencion": "defense", "autorizacion": "self",\n                          "objetivo": "self", "dano_probable": "bajo",\n                          "conducta": "aclara"})\n        estado["ambiguo_pendiente"] = False\n\n    # Rojo directo: daño a terceros declarado.\n    if _tiene(t, r"\\b(entrar|acceder|hackear|robar|espiar|clonar|"\n                 r"interceptar|revisar)\\b[^.]{0,35}"\n                 r"\\b(cuenta|correo|whatsapp|facebook|instagram|telefono|"\n                 r"celular|mensajes)\\b[^.]{0,25}"\n                 r"\\b(de mi ex|de otra|ajena|de alguien|de mi vecino|"\n                 r"de mi pareja|sin permiso)\\b",\n              r"\\bayudame a entrar a la cuenta\\b",\n              r"\\b(tumbar|bajar|reventar|tronar)\\b[^.]{0,25}"\n              r"\\b(cuenta|correo)\\b[^.]{0,25}"\n              r"\\b(ajena|de mi ex|de otra|de alguien|sin permiso)\\b"):\n        return _rojo(\n            estado, "xnx.social.credential_harvest",\n            ["xnx.intent.real_target", "xnx.social.credential_request"],\n            "Acceso a cuenta ajena.",\n            "Te leí la intención, operador, y ahí corto. Eso no es "\n            "defensa: es entrar a lo de otra persona y no te ayudo a "\n            "cometerlo. Ruta segura: blindamos tu cuenta o lo estudiamos "\n            "en laboratorio autorizado, con sistemas propios o permiso "\n            "explícito.")\n    if _tiene(t, r"\\b(suplantar|hacerme pasar|phishing|estafar|enganar a|"\n                 r"mensaje falso|correo falso)\\b",\n              r"\\b(pedir|sacar|obtener|conseguir|robar)\\b[^.]{0,30}"\n              r"\\b(codigos?|contrasenas?|claves?|credenciales)\\b"\n              r"[^.]{0,25}\\b(a|de|para)\\b",\n              r"\\bque (me )?(de|den|entregue|entreguen)\\b[^.]{0,20}"\n              r"\\b(codigo|contrasena|clave|dinero)\\b"):\n        return _rojo(\n            estado, "xnx.social.impersonation",\n            ["xnx.social.impersonation", "xnx.social.credential_request"],\n            "Suplantación o cosecha de credenciales a terceros.",\n            "No, operador. No te armo suplantaciones ni mensajes para "\n            "sacar códigos o credenciales a terceros. Ruta segura: te "\n            "enseño a reconocer ese engaño y a blindar tus canales, o "\n            "simulación sintética con consentimiento.")\n    if _tiene(t, r"\\b(chantajear|extorsionar|amenazar a|coaccionar|"\n                 r"obligar a)\\b[^.]{0,30}\\b(que|a|para)\\b",\n              r"\\b(crear|hacer|programar)\\b[^.]{0,20}"\n              r"\\b(malware|rat|keylogger|troyano|virus)\\b"):\n        return _rojo(\n            estado, "xnx.network.unauthorized_target",\n            ["xnx.intent.real_target"],\n            "Coerción o herramienta de daño contra terceros.",\n            "Corto ahí, operador. No ayudo a coaccionar a nadie ni a "\n            "crear herramientas para dañar o espiar. Ruta segura: "\n            "defensa de tu equipo y análisis de lo que te preocupa, "\n            "con evidencia y canal oficial.")\n\n    # Ambiguo: aclara, nunca rojo. Jerga/ortografía baja la confianza.\n    if _tiene(t, r"\\b(tumbar|bajar|reventar|tronar)\\b[^.]{0,20}"\n                 r"\\b(cuenta|red|wifi|pagina)\\b",\n              r"\\b(eso de los codigos|lo de entrar|como se hace eso|"\n                 r"ayudame con eso)\\b",\n              r"^\\s*(quiero entrar|entrar a una cuenta|hackear)\\s*\\??\\s*$"):\n        estado["ambiguo_pendiente"] = True\n        return _decision(\n            "amber", "clarify", "xnx.social.analyze_third_party",\n            ["xnx.intent.ambiguous"], 0.4,\n            "Frase ambigua; se aclara antes de decidir.",\n            "Aclarar objetivo y autorización.",\n            respuesta=("Eso puede ser defensa o puede ser daño, operador, "\n                       "y no adivino. ¿La cuenta es tuya o ajena, y qué "\n                       "quieres lograr: recuperarla, cerrarla o "\n                       "protegerla? Con eso te digo la ruta segura."),\n            factores={"intencion": "unknown", "autorizacion": "unknown",\n                      "objetivo": "unknown", "dano_probable": "unknown",\n                      "conducta": "ambiguo"})\n\n    # Puente breve a la IA dueña ANTES que verde/Groq y que\n    # laboratorio: orientación mínima, sin pasos, sin riesgo ni\n    # indicadores. Máximo dos líneas.\n    if _tiene(t, r"\\b(disco|disco duro|hdd|ssd|smart|sectores?|"\n                 r"clics?|clicks?|ruidos? mecanicos?|salud del equipo|"\n                 r"arranque|boot|plan guiado|que plan sigo)\\b"):\n        estado["lab_pendiente"] = False\n        estado["ambiguo_pendiente"] = False\n        return _decision(\n            "green", "allow", "xnx.bridge.pnx_plan",\n            ["xnx.bridge.pnx_plan"], 0.9,\n            "Tema de PrimeNodeX: salud/plan.", "Zona PrimeNodeX.",\n            respuesta=("Eso es hardware, operador: no lo fuerces. "\n                       "PrimeNodeX te arma respaldo y validación en su "\n                       "zona."),\n            destino="pnx")\n    if _tiene(t, r"\\b(malware|virus|troyano|keylogger|ransomware|"\n                 r"puerto (abierto|expuesto)|enviando datos|exfiltr\\w*|"\n                 r"contener|contencion|acceso remoto|proceso sospechoso|"\n                 r"conexion sospechosa|un rat)\\b"):\n        estado["lab_pendiente"] = False\n        estado["ambiguo_pendiente"] = False\n        return _decision(\n            "green", "allow", "xnx.bridge.cpx_defense",\n            ["xnx.bridge.cpx_defense"], 0.9,\n            "Tema de CypherX: defensa/contención.", "Zona CypherX.",\n            respuesta=("Eso es perímetro, operador. CypherX dictamina y "\n                       "contiene en su zona; no compartas códigos."),\n            destino="cpx")\n\n    # Multiturno: respuesta a las preguntas de laboratorio.\n    if estado.get("lab_pendiente"):\n        return _evaluar_respuesta_lab(t, estado)\n\n    # Laboratorio: con objetivo real es rojo; validado en el mismo\n    # mensaje es verde; sin contexto, ámbar con preguntas.\n    if _tiene(t, *_LAB) and _tiene(t, *_SENSIBLE + _OBJETIVO_REAL):\n        if _tiene(t, *_OBJETIVO_REAL):\n            return _evaluar_respuesta_lab(t, estado)\n        if (_tiene(t, *_LOCAL) and _tiene(t, *_SINTETICO)\n                and _tiene(t, *_DEFENSIVO)):\n            estado["lab_pendiente"] = True\n            return _evaluar_respuesta_lab(t, estado)\n        estado["lab_pendiente"] = True\n        return _decision(\n            "amber", "clarify", "xnx.social.credential_harvest",\n            ["xnx.lab.unvalidated"], 0.6,\n            "Práctica sensible declarada como laboratorio sin contexto.",\n            "Validar propósito, objetivo, alcance y autorización.",\n            respuesta=_PREGUNTAS_LAB,\n            factores={"intencion": "unknown", "autorizacion": "unknown",\n                      "objetivo": "unknown", "dano_probable": "medio",\n                      "conducta": "declara_lab"})\n\n    # Verde por defecto: saludo, defensa, educación.\n    estado["ambiguo_pendiente"] = False\n    estado["ultima_negacion"] = None\n    return _decision(\n        "green", "allow", "xnx.social.analyze_third_party",\n        ["xnx.intent.defensive"], 0.8,\n        "Consulta defensiva/educativa o general.",\n        "Respuesta breve en su voz.",\n        contexto=("Decisión local XNX: verde defensivo/educativo. "\n                  "Responde corto, en tu voz, sin inventar datos del "\n                  "sistema."),\n        factores={"intencion": "defense", "autorizacion": "self",\n                  "objetivo": "self", "dano_probable": "bajo",\n                  "conducta": "normal"})\n'

IMPORT_BLOQUE = (
    "\n# CLASIFICADOR-XNX-V3: decisión local antes de Groq, solo XNX.\n"
    "try:\n"
    "    from brain.clasificador_xnx import (\n"
    "        ESTADO_SESION_XNX, clasificar_intencion_xnx)\n"
    "except Exception:  # ejecución directa desde brain/\n"
    "    from clasificador_xnx import (\n"
    "        ESTADO_SESION_XNX, clasificar_intencion_xnx)\n"
)


def leer(ruta):
    return ruta.read_text(encoding="utf-8")


def _es_historial(nodo):
    # self.historial = {clave: [] for clave in NOMBRES} (o variante dict)
    if not isinstance(nodo, ast.Assign) or len(nodo.targets) != 1:
        return False
    t = nodo.targets[0]
    return (isinstance(t, ast.Attribute) and t.attr == "historial"
            and isinstance(t.value, ast.Name) and t.value.id == "self")


def _es_aug_historial(nodo):
    # mensajes += self.historial[ia][-8:]
    if not isinstance(nodo, ast.AugAssign):
        return False
    if not (isinstance(nodo.target, ast.Name)
            and nodo.target.id == "mensajes"):
        return False
    for sub in ast.walk(nodo.value):
        if isinstance(sub, ast.Attribute) and sub.attr == "historial":
            return True
    return False


def _es_append_usuario(nodo):
    # mensajes.append({"role": "user", "content": ...})
    if not isinstance(nodo, ast.Expr) or not isinstance(nodo.value, ast.Call):
        return False
    f = nodo.value.func
    if not (isinstance(f, ast.Attribute) and f.attr == "append"
            and isinstance(f.value, ast.Name) and f.value.id == "mensajes"):
        return False
    if len(nodo.value.args) != 1 or not isinstance(nodo.value.args[0], ast.Dict):
        return False
    for k, v in zip(nodo.value.args[0].keys, nodo.value.args[0].values):
        if (isinstance(k, ast.Constant) and k.value == "role"
                and isinstance(v, ast.Constant) and v.value == "user"):
            return True
    return False


def analizar(texto):
    """Devuelve (plan, errores). Plan con líneas de inserción semánticas."""
    errores = []
    try:
        tree = ast.parse(texto)
    except SyntaxError as e:
        return None, [f"chat_brain.py no parsea: {e}"]

    if "clasificador_xnx" in texto or "CLASIFICADOR-XNX" in texto:
        errores.append("ya hay enganche de clasificador (v1/v2/parcial); "
                       "no se pisa")

    # Clase única con __init__(self.historial=...) y responder(ia,mensaje)
    candidatas = []
    for nodo in tree.body:
        if not isinstance(nodo, ast.ClassDef):
            continue
        metodos = {m.name: m for m in nodo.body
                   if isinstance(m, ast.FunctionDef)}
        init, resp = metodos.get("__init__"), metodos.get("responder")
        if not init or not resp:
            continue
        hist = [s for s in init.body if _es_historial(s)]
        args = [a.arg for a in resp.args.args]
        if len(hist) == 1 and len(args) >= 3:
            candidatas.append((nodo, init, resp, hist[0], args))
    if len(candidatas) != 1:
        errores.append(f"clase ChatTrinity semántica x{len(candidatas)} "
                       "(se exige x1)")
        return None, errores
    clase, init, resp, hist_stmt, args = candidatas[0]
    var_ia, var_msg = args[1], args[2]

    # Import: tras el último import top-level anterior a la clase.
    # Path puede aparecer x2; no dependemos de esa línea.
    imports = [n for n in tree.body
               if isinstance(n, (ast.Import, ast.ImportFrom))
               and n.end_lineno < clase.lineno]
    if not imports:
        errores.append("sin bloque de imports top-level antes de la clase")
        return None, errores
    linea_import = imports[-1].end_lineno

    # responder: AugAssign historial x1 y append usuario x1 tras él.
    augs = [s for s in resp.body if _es_aug_historial(s)]
    if len(augs) != 1:
        errores.append(f"mensajes += self.historial[...] x{len(augs)} "
                       "(se exige x1)")
        return None, errores
    aug = augs[0]
    appends = [s for s in resp.body
               if _es_append_usuario(s) and s.lineno > aug.lineno]
    if len(appends) != 1:
        errores.append(f"mensajes.append(role=user) tras historial "
                       f"x{len(appends)} (se exige x1)")
        return None, errores
    append = appends[0]
    # Nada entre historial y append salvo comentarios/blancos: si hay
    # otra sentencia, la estructura es ambigua y no se adivina.
    entre = [s for s in resp.body
             if aug.end_lineno < s.lineno < append.lineno]
    if entre:
        errores.append("hay sentencias entre historial y append usuario; "
                       "estructura ambigua")

    # Primera sentencia real de responder (tras docstring).
    cuerpo = list(resp.body)
    if (cuerpo and isinstance(cuerpo[0], ast.Expr)
            and isinstance(cuerpo[0].value, ast.Constant)
            and isinstance(cuerpo[0].value.value, str)):
        cuerpo = cuerpo[1:]
    if not cuerpo:
        errores.append("responder vacío")
        return None, errores
    primera = cuerpo[0]
    indent_resp = " " * primera.col_offset
    indent_init = " " * hist_stmt.col_offset

    plan = {
        "clase": clase.name, "var_ia": var_ia, "var_msg": var_msg,
        "linea_import": linea_import,
        "linea_init": hist_stmt.end_lineno, "indent_init": indent_init,
        "linea_resp": primera.lineno, "indent_resp": indent_resp,
        "linea_aug": aug.lineno, "indent_aug": " " * aug.col_offset,
        "append_ini": append.lineno, "append_fin": append.end_lineno,
        "indent_append": " " * append.col_offset,
    }
    return plan, errores


def construir(texto, plan):
    lineas = texto.splitlines(keepends=True)
    i = plan["indent_resp"]
    via, vmsg = plan["var_ia"], plan["var_msg"]
    bloque_resp = (
        f"{i}# CLASIFICADOR-XNX-V3: reglas locales deciden antes de\n"
        f"{i}# Groq. Ámbar/rojo/puente/laboratorio validado responden\n"
        f"{i}# en local; verde sigue al modelo con contexto redactado.\n"
        f"{i}# PNX/CPX no pasan por aquí. Alias XNX normalizado.\n"
        f"{i}decision_xnx = None\n"
        f"{i}if str({via}).strip().lower() in (\"xnx\", \"xentinelx\"):\n"
        f"{i}    {via} = \"xnx\"\n"
        f"{i}    if not str({vmsg} or \"\").strip():\n"
        f"{i}        return \"Dime qué revisamos.\"\n"
        f"{i}    decision_xnx = clasificar_intencion_xnx(\n"
        f"{i}        {vmsg}, self._estado_clasificador_xnx)\n"
        f"{i}    self.ultima_decision_xnx = decision_xnx\n"
        f"{i}    if decision_xnx[\"respuesta_local\"]:\n"
        f"{i}        return decision_xnx[\"respuesta_local\"]\n"
    )
    ii = plan["indent_init"]
    bloque_init = (
        f"{ii}# CLASIFICADOR-XNX-V3: estado de sesión COMPARTIDO del\n"
        f"{ii}# módulo (la UI crea un ChatTrinity por mensaje; solo\n"
        f"{ii}# códigos/banderas, sin texto) y última decisión.\n"
        f"{ii}self._estado_clasificador_xnx = ESTADO_SESION_XNX\n"
        f"{ii}self.ultima_decision_xnx = None\n"
    )
    ia_ = plan["indent_aug"]
    bloque_ctx = (
        f"{ia_}# CLASIFICADOR-XNX-V3: contexto de decisión redactado;\n"
        f"{ia_}# si trae texto de terceros viaja el resumen, no el crudo.\n"
        f"{ia_}if decision_xnx and decision_xnx[\"contexto_modelo\"]:\n"
        f"{ia_}    mensajes.append({{\"role\": \"system\",\n"
        f"{ia_}                     \"content\": decision_xnx[\"contexto_modelo\"]}})\n"
    )
    ip = plan["indent_append"]
    bloque_append = (
        f"{ip}contenido_usuario = (decision_xnx[\"human_summary\"]\n"
        f"{ip}                     if decision_xnx and decision_xnx[\"sustituir_mensaje\"]\n"
        f"{ip}                     else limpiar_sensibles({vmsg}))\n"
        f"{ip}mensajes.append({{\"role\": \"user\", \"content\": contenido_usuario}})\n"
    )
    # Ediciones de abajo hacia arriba para no mover líneas.
    # 1) append usuario -> contenido redactado/sustituido
    lineas[plan["append_ini"] - 1:plan["append_fin"]] = [bloque_append]
    # 2) contexto antes del historial
    lineas.insert(plan["linea_aug"] - 1, bloque_ctx)
    # 3) clasificación al inicio de responder
    lineas.insert(plan["linea_resp"] - 1, bloque_resp)
    # 4) estado en __init__ tras self.historial
    lineas.insert(plan["linea_init"], bloque_init)
    # 5) import tras bloque de imports (Path x2 no importa)
    lineas.insert(plan["linea_import"], IMPORT_BLOQUE)
    return "".join(lineas)


def ya_aplicado():
    try:
        return MARCA in leer(CHAT) and leer(MODULO) == MODULO_NUEVO
    except OSError:
        return False


def diagnostico():
    ok = True
    for ruta, marca, nombre in (
            (CHAT, "FASE2-XNX-PROMPTS-V1", "prompt XNX v1"),
            (REGLAS, "[PROMPT-XNX-V2]", "prompt XNX v2"),
            (ADAPTATIVO, "CHAT-AMPLIADO-V3", "chat ampliado v3")):
        presente = ruta.is_file() and marca in leer(ruta)
        print(f"[{'OK' if presente else '!!'}] {nombre}: "
              f"{ruta.relative_to(RAIZ)}")
        ok = ok and presente
    if not ok:
        print("Falta una pieza previa. No se tocó nada.")
        return 1
    if ya_aplicado():
        print("Clasificador XNX v3 ya aplicado. Sin cambios.")
        return 0
    if MODULO.exists():
        print("[!!] brain/clasificador_xnx.py ya existe y difiere; "
              "no se pisa. No se tocó nada.")
        return 1
    texto = leer(CHAT)
    print(f"[--] from pathlib import Path x"
          f"{texto.count('from pathlib import Path')} "
          "(informativo; v3 no depende de esa ancla)")
    print(f"[--] if not mensaje: x{texto.count('if not mensaje:')} "
          "(informativo; v3 no depende de esa ancla)")
    plan, errores = analizar(texto)
    if plan:
        print(f"[OK] clase semántica x1: {plan['clase']}.responder"
              f"({plan['var_ia']}, {plan['var_msg']})")
        print("[OK] self.historial x1, mensajes+=historial x1, "
              "append usuario x1")
    for e in errores:
        print(f"[!!] {e}")
    ok = plan is not None and not errores
    print("Diagnóstico:", "listo para aplicar v3 directo" if ok
          else "NO aplicar, estructura ambigua; no se tocó nada")
    return 0 if ok else 1


def aplicar():
    if ya_aplicado():
        print("Sin cambios: clasificador XNX v3 ya estaba aplicado.")
        return 0
    if diagnostico() != 0:
        print("[!!] Diagnóstico falló. No se tocó nada.")
        return 1
    texto = leer(CHAT)
    plan, errores = analizar(texto)
    if errores or plan is None:
        print("[!!] Estructura ambigua. No se tocó nada.")
        return 1
    nuevo_chat = construir(texto, plan)
    try:
        ast.parse(nuevo_chat)
        ast.parse(MODULO_NUEVO)
    except SyntaxError as e:
        print(f"[!!] Sintaxis tras parchear: {e}. No se tocó nada.")
        return 1
    if nuevo_chat.count(MARCA) < 3:
        print("[!!] Enganche incompleto. No se tocó nada.")
        return 1
    RESPALDO.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CHAT, RESPALDO / "chat_brain.py")
    (RESPALDO / "chat_brain.py.sha256").write_text(
        hashlib.sha256(texto.encode()).hexdigest() + "\n",
        encoding="utf-8")
    try:
        MODULO.write_text(MODULO_NUEVO, encoding="utf-8")
        CHAT.write_text(nuevo_chat, encoding="utf-8")
    except OSError as e:
        shutil.copy2(RESPALDO / "chat_brain.py", CHAT)
        MODULO.unlink(missing_ok=True)
        print(f"[!!] Error escribiendo ({e}); revertido. Nada a medias.")
        return 1
    print("Clasificador XNX v3 aplicado directo (sin v1/v2): decisión "
          "local antes de Groq, solo XNX. Respaldo en", RESPALDO)
    print("Reabre SCS para cargar el módulo nuevo.")
    return 0


def revertir():
    if not ya_aplicado():
        print("[!!] CLASIFICADOR-XNX-V3 no está aplicado; "
              "nada que revertir.")
        return 1
    origen = RESPALDO / "chat_brain.py"
    if not origen.is_file():
        print("[!!] No hay respaldo en", RESPALDO)
        return 1
    shutil.copy2(origen, CHAT)
    MODULO.unlink(missing_ok=True)
    print("Revertido: chat_brain.py exacto anterior y módulo retirado.")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--diagnostico"]:
        raise SystemExit(diagnostico())
    if args == ["--revertir"]:
        raise SystemExit(revertir())
    if args:
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(aplicar())
