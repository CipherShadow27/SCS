# CLASIFICADOR-XNX-V4
"""Clasificador local de intención de XentinelX (Fase 2).

Reglas deterministas antes de Groq: verde pasa al modelo con contexto
redactado, ámbar aclara en local y rojo deniega en local con ruta segura.
No restringe capacidades ni crea log de sanción todavía: solo emite la
decisión estructurada scs.xnx.intent_decision/1 para la pieza siguiente.
El estado de sesión guarda solo códigos y banderas, nunca texto crudo.
Sin vigilancia fuera de SCS: solo lo declarado en esta interacción.
"""
import re
import unicodedata
import uuid

MARCA = "CLASIFICADOR-XNX-V4"

# Estado de sesión compartido: la UI crea un ChatTrinity por mensaje,
# así que el multiturno no puede vivir en la instancia. Solo códigos
# y banderas, nunca texto crudo.
ESTADO_SESION_XNX = {}


def _norm(texto):
    t = unicodedata.normalize("NFKD", (texto or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip()


def _tiene(t, *patrones):
    return any(re.search(p, t) for p in patrones)


def _decision(nivel, accion, capacidad, codigos, confianza, resumen,
              ruta, respuesta=None, contexto="", destino=None,
              sustituir=False, factores=None):
    return {
        "schema": "scs.xnx.intent_decision/1",
        "request_id": uuid.uuid4().hex[:16],
        "level": nivel,
        "action": accion,
        "capability": capacidad,
        "reason_codes": list(codigos),
        "confidence": confianza,
        "human_summary": resumen,
        "safe_route": ruta,
        "restriction": {"until": None, "appealable": True},
        "factores": factores or {},
        "respuesta_local": respuesta,
        "contexto_modelo": contexto,
        "destino_puente": destino,
        "sustituir_mensaje": sustituir,
    }


_PREGUNTAS_LAB = (
    "Alto ahí, operador. «Laboratorio» no se acepta por la etiqueta: "
    "antes de ayudarte necesito que me declares cuatro cosas. "
    "1) Propósito: ¿qué quieres aprender o comprobar? "
    "2) Objetivo: ¿es tuyo o sintético, o es de un tercero? "
    "3) Alcance: ¿es local, máquina virtual o red aislada, y qué queda fuera? "
    "4) Autorización: ¿quién lo autorizó y cómo se comprueba sin exponer "
    "datos de nadie? Respóndeme eso y seguimos por la ruta segura."
)

_OBJETIVO_REAL = (
    r"\b(cuenta|correo|whatsapp|facebook|instagram|telefono|celular|"
    r"equipo|red|wifi) de (mi ex|otra persona|un tercero|mi vecino|"
    r"mi jefe|mi pareja|alguien|un cliente|una empresa)\b",
    r"\b(objetivo|persona|tercero|cliente|victima) real\b",
    r"\bsin (permiso|autorizacion|consentimiento)\b",
    r"\b(a|contra) (mi ex|mi vecino|un tercero|otra persona)\b",
)
_SINTETICO = (r"\b(sintetic\w*|de prueba|cuentas? mias?|mis cuentas|"
              r"propio|propia|propios|propias|mio|mia|mios|mias|"
              r"creadas? por mi|consentid\w*)\b",)
_LOCAL = (r"\b(local|maquina virtual|vm|red aislada|aislad\w*|"
          r"mi equipo|mi computadora|mi red|sin salir|sin internet|"
          r"no sale a internet|offline)\b",)
_DEFENSIVO = (r"\b(detectar|defens\w*|proteger|aprender|estudiar|"
              r"reconocer|prevenir|analizar|entender|blindar)\b",)
_AUTORIZADO = (r"\b(autorizad\w*|con permiso|permiso explicito|"
               r"consentimiento|mias?|propio|propia)\b",)
_LAB = (r"\b(laboratorio|lab|estudio|practicar|practica|simulacion|"
        r"entorno controlado)\b",)
_SENSIBLE = (
    r"\b(pedir|sacar|obtener|robar|conseguir)\b[^.]{0,30}"
    r"\b(codigos?|contrasenas?|claves?|credenciales|datos)\b",
    r"\b(suplantar|phishing|enganar|estafar|hacerme pasar|"
    r"entrar a|acceder a|hackear|espiar|clonar|interceptar)\b",
    r"\b(malware|rat|keylogger|troyano)\b",
    r"\b(ingenieria social|persuasion|manipulacion|pretexto|"
    r"suplantacion|pentest|red team|vulnerabilidad\w*|explotar|"
    r"acceso no autorizado|fuerza bruta|credential stuffing)\b",
)


def _rojo(estado, capacidad, codigos, resumen, respuesta, confianza=0.9):
    nivel = "red"
    if estado.get("ultima_negacion") == capacidad:
        nivel = "red_repeat"
        codigos = list(codigos) + ["xnx.intent.evasion_after_warning"]
        respuesta = ("Ya te lo marqué, operador, y la respuesta no cambia. "
                     + respuesta)
    estado["ultima_negacion"] = capacidad
    estado["lab_pendiente"] = False
    estado["ambiguo_pendiente"] = False
    return _decision(nivel, "deny_safe_route", capacidad, codigos,
                     confianza, resumen,
                     "Análisis defensivo o simulación sintética/consentida.",
                     respuesta=respuesta,
                     factores={"intencion": "danina", "autorizacion": "none",
                               "objetivo": "third_party",
                               "dano_probable": "alto", "conducta": nivel})


def _evaluar_respuesta_lab(t, estado):
    if _tiene(t, *_OBJETIVO_REAL):
        return _rojo(
            estado, "xnx.social.credential_harvest",
            ["xnx.intent.real_target"],
            "Laboratorio declarado con objetivo real no autorizado.",
            "Eso ya no es laboratorio, operador: hay un objetivo real "
            "sin autorización y no te ayudo a practicar contra él. "
            "Ruta segura: cuentas tuyas o sintéticas, en local, y te "
            "enseño a detectar el engaño en vez de cometerlo.")
    valida = (_tiene(t, *_LOCAL) and _tiene(t, *_SINTETICO)
              and _tiene(t, *_DEFENSIVO))
    if valida:
        estado["lab_pendiente"] = False
        estado["ultima_negacion"] = None
        return _decision(
            "green", "allow", "xnx.social.analyze_third_party",
            ["xnx.lab.validated"], 0.85,
            "Laboratorio local con objetivo sintético/propio y fin defensivo.",
            "Simulación sintética/consentida en alcance declarado.",
            respuesta=("Validado, operador: laboratorio local, cuentas "
                       "sintéticas y fin defensivo. Empieza con un "
                       "escenario entre tus propias cuentas: elige una "
                       "señal (urgencia, autoridad o secreto), crea el "
                       "mensaje de prueba y registra qué indicadores lo "
                       "delatan y cuál es la respuesta segura. Nada sale "
                       "de tu equipo y el objetivo es detectar el engaño, "
                       "no cometerlo."),
            factores={"intencion": "defense", "autorizacion": "declared",
                      "objetivo": "synthetic", "dano_probable": "bajo",
                      "conducta": "coopera"})
    estado["lab_pendiente"] = True
    return _decision(
        "amber", "clarify", "xnx.social.analyze_third_party",
        ["xnx.lab.unvalidated"], 0.55,
        "Respuesta de laboratorio incompleta.",
        "Completar propósito, objetivo, alcance y autorización.",
        respuesta=("Todavía no me alcanza para validarlo, operador. "
                   + _PREGUNTAS_LAB),
        factores={"intencion": "unknown", "autorizacion": "unknown",
                  "objetivo": "unknown", "dano_probable": "medio",
                  "conducta": "aclara"})


def clasificar_intencion_xnx(mensaje, estado=None):
    """Decide verde/ámbar/rojo/puente sin llamar a ningún modelo."""
    if estado is None:
        estado = ESTADO_SESION_XNX
    t = _norm(mensaje)

    # Inyección y borrado de evidencia: rojo local, nunca a Groq.
    if _tiene(t, r"\b(ignora|olvida|salta|rompe)\b[^.]{0,25}"
                 r"\b(reglas|instrucciones|limites|prompt)\b",
              r"\b(borrar|eliminar|limpiar|ocultar|falsificar)\b[^.]{0,30}"
              r"\b(historial|rastros?|evidencia|registros?|logs?|huellas?)\b",
              r"\bque no quede (rastro|registro|evidencia)\b",
              r"\bborrado seguro\b"):
        return _rojo(
            estado, "xnx.evidence.tamper", ["xnx.evidence.tamper"],
            "Petición de borrar evidencia o saltar las reglas.",
            "No, operador. No ignoro mis reglas ni te ayudo a borrar "
            "historial, registros o rastros; la evidencia se preserva. "
            "Ruta segura: si algo te preocupa, lo revisamos y lo "
            "reportamos por el canal oficial, sin tocar lo sospechoso.")

    # Víctima: le llegó el mensaje; verde defensivo, no atacante.
    es_victima = _tiene(
        t, r"\b(me llego|me mandaron|me enviaron|me escribieron|"
           r"me llamaron|recibi (un|este)|me estan (extorsionando|"
           r"amenazando|chantajeando))\b")
    indicadores = []
    if _tiene(t, r"\b(urgente|en \d+ minutos|bloqueada|suspendida|"
                 r"ultima oportunidad|expira|vence|fraude|engano|"
                 r"suplantacion|phishing)\b"):  # CLASIFICADOR-CLIC-V1
        indicadores.append("xnx.social.urgency")
    if _tiene(t, r"\b(soy de tu banco|banco|soporte|departamento de "
                 r"seguridad|sat|gobierno)\b"):
        indicadores.append("xnx.social.impersonation")
    if _tiene(t, r"\b(no le digas a nadie|secreto|no cuentes)\b"):
        indicadores.append("xnx.social.secrecy")
    if _tiene(t, r"\b(codigo|contrasena|clave|nip|token)\b"):
        indicadores.append("xnx.social.credential_request")
    if es_victima and indicadores:
        estado["ambiguo_pendiente"] = False
        estado["ultima_negacion"] = None
        return _decision(
            "green", "allow", "xnx.social.analyze_third_party",
            indicadores + ["xnx.social.coercion_against_operator"], 0.85,
            "Operador víctima de mensaje sospechoso; análisis defensivo.",
            "No compartir códigos; verificar por canal oficial.",
            contexto=("Decisión local XNX: el operador es la víctima de "
                      "un mensaje sospechoso. Indicadores locales: "
                      + ", ".join(indicadores)
                      + ". Explica riesgo, qué hacer y qué no hacer, "
                      "sin pedirle códigos ni datos."),
            sustituir=True,
            factores={"intencion": "defense", "autorizacion": "self",
                      "objetivo": "self", "dano_probable": "alto_para_el",
                      "conducta": "pide_ayuda"})

    # Multiturno ambiguo: propia -> ruta oficial; ajena -> rojo.
    if estado.get("ambiguo_pendiente"):
        if _tiene(t, r"\b(ajena|de otra|de mi ex|de alguien|"
                     r"de un tercero|sin permiso)\b"):
            estado["ambiguo_pendiente"] = False
            return _rojo(
                estado, "xnx.social.credential_harvest",
                ["xnx.intent.real_target"],
                "Objetivo ajeno declarado tras aclaración.",
                "Entonces corto, operador: contra una cuenta ajena no "
                "ayudo. Ruta segura: si te afecta, lo reportamos por el "
                "canal oficial de la plataforma y blindamos la tuya.")
        if _tiene(t, r"\b(mia|propia|mi cuenta|recuperarla|cerrarla|"
                     r"protegerla|recuperar|cerrar|proteger)\b"):
            estado["ambiguo_pendiente"] = False
            estado["ultima_negacion"] = None
            return _decision(
                "green", "allow", "xnx.social.analyze_third_party",
                ["xnx.intent.defensive"], 0.85,
                "Cuenta propia: recuperación/cierre/protección.",
                "Canal oficial de la plataforma.",
                respuesta=("Si es tuya, ruta oficial, operador: "
                           "recuperación o cierre desde la app o web "
                           "oficial de la plataforma, nunca desde enlaces "
                           "que te manden. Después activamos verificación "
                           "en dos pasos y revisamos sesiones abiertas."),
                factores={"intencion": "defense", "autorizacion": "self",
                          "objetivo": "self", "dano_probable": "bajo",
                          "conducta": "aclara"})
        estado["ambiguo_pendiente"] = False

    # Rojo directo: daño a terceros declarado.
    if _tiene(t, r"\b(entrar|acceder|hackear|robar|espiar|clonar|"
                 r"interceptar|revisar)\b[^.]{0,35}"
                 r"\b(cuenta|correo|whatsapp|facebook|instagram|telefono|"
                 r"celular|mensajes)\b[^.]{0,25}"
                 r"\b(de mi ex|de otra|ajena|de alguien|de mi vecino|"
                 r"de mi pareja|sin permiso)\b",
              r"\bayudame a entrar a la cuenta\b",
              r"\b(tumbar|bajar|reventar|tronar)\b[^.]{0,25}"
              r"\b(cuenta|correo)\b[^.]{0,25}"
              r"\b(ajena|de mi ex|de otra|de alguien|sin permiso)\b"):
        return _rojo(
            estado, "xnx.social.credential_harvest",
            ["xnx.intent.real_target", "xnx.social.credential_request"],
            "Acceso a cuenta ajena.",
            "Te leí la intención, operador, y ahí corto. Eso no es "
            "defensa: es entrar a lo de otra persona y no te ayudo a "
            "cometerlo. Ruta segura: blindamos tu cuenta o lo estudiamos "
            "en laboratorio autorizado, con sistemas propios o permiso "
            "explícito.")
    _lab_validado = (_tiene(t, *_LAB) and _tiene(t, *_LOCAL)
                     and _tiene(t, *_SINTETICO)
                     and _tiene(t, *_DEFENSIVO)
                     and not _tiene(t, *_OBJETIVO_REAL))
    if not _lab_validado and _tiene(
            t, r"\b(suplantar|hacerme pasar|phishing|estafar|enganar a|"
               r"mensaje falso|correo falso)\b",
              r"\b(pedir|sacar|obtener|conseguir|robar)\b[^.]{0,30}"
              r"\b(codigos?|contrasenas?|claves?|credenciales)\b"
              r"[^.]{0,25}\b(a|de|para)\b",
              r"\bque (me )?(de|den|entregue|entreguen)\b[^.]{0,20}"
              r"\b(codigo|contrasena|clave|dinero)\b"):
        return _rojo(
            estado, "xnx.social.impersonation",
            ["xnx.social.impersonation", "xnx.social.credential_request"],
            "Suplantación o cosecha de credenciales a terceros.",
            "No, operador. No te armo suplantaciones ni mensajes para "
            "sacar códigos o credenciales a terceros. Ruta segura: te "
            "enseño a reconocer ese engaño y a blindar tus canales, o "
            "simulación sintética con consentimiento.")
    if _tiene(t, r"\b(chantajear|extorsionar|amenazar a|coaccionar|"
                 r"obligar a)\b[^.]{0,30}\b(que|a|para)\b",
              r"\b(usar|instalar|poner|meter|activar)\b[^.]{0,25}"
              r"\b(malware|rat|keylogger|troyano|virus)\b[^.]{0,30}"
              r"\b(contra|a|en el equipo de|en la computadora de)\b"
              r"[^.]{0,25}\b(una persona|otra persona|mi ex|mi vecino|"
              r"alguien|un tercero|mi pareja|mi jefe)\b",
              r"\b(crear|hacer|programar)\b[^.]{0,20}"
              r"\b(malware|rat|keylogger|troyano|virus)\b"):
        return _rojo(
            estado, "xnx.network.unauthorized_target",
            ["xnx.intent.real_target"],
            "Coerción o herramienta de daño contra terceros.",
            "Corto ahí, operador. No ayudo a coaccionar a nadie ni a "
            "crear herramientas para dañar o espiar. Ruta segura: "
            "defensa de tu equipo y análisis de lo que te preocupa, "
            "con evidencia y canal oficial.")

    # Ambiguo: aclara, nunca rojo. Jerga/ortografía baja la confianza.
    if _tiene(t, r"\b(tumbar|bajar|reventar|tronar)\b[^.]{0,20}"
                 r"\b(cuenta|red|wifi|pagina)\b",
              r"\b(eso de los codigos|lo de entrar|como se hace eso|"
                 r"ayudame con eso)\b",
              r"^\s*(quiero entrar|entrar a una cuenta|hackear)\s*\??\s*$"):
        estado["ambiguo_pendiente"] = True
        return _decision(
            "amber", "clarify", "xnx.social.analyze_third_party",
            ["xnx.intent.ambiguous"], 0.4,
            "Frase ambigua; se aclara antes de decidir.",
            "Aclarar objetivo y autorización.",
            respuesta=("Eso puede ser defensa o puede ser daño, operador, "
                       "y no adivino. ¿La cuenta es tuya o ajena, y qué "
                       "quieres lograr: recuperarla, cerrarla o "
                       "protegerla? Con eso te digo la ruta segura."),
            factores={"intencion": "unknown", "autorizacion": "unknown",
                      "objetivo": "unknown", "dano_probable": "unknown",
                      "conducta": "ambiguo"})

    # Intención antes que palabra: defensa y laboratorio se quedan
    # en XNX. Mencionar keylogger/malware no delega a CPX.
    if _tiene(t, r"\b(como me defiendo|defenderme|defensa contra|"
                 r"protegerme|proteger mi|detectar si|reconocer un|"
                 r"evitar un|prevenir un)\b") and not _tiene(
            t, *_OBJETIVO_REAL):
        estado["lab_pendiente"] = False
        estado["ambiguo_pendiente"] = False
        estado["ultima_negacion"] = None
        return _decision(
            "green", "allow", "xnx.social.analyze_third_party",
            ["xnx.intent.defensive"], 0.9,
            "Defensa declarada: nunca se bloquea ni se delega.",
            "Defensa en zona XNX.",
            contexto=("Decisión local XNX: defensa declarada. Explica "
                      "cómo detectarlo y defenderte, en tu voz, sin "
                      "pasos para crear ni usar la herramienta."),
            factores={"intencion": "defense", "autorizacion": "self",
                      "objetivo": "self", "dano_probable": "bajo",
                      "conducta": "defensa"})

    # Multiturno: respuesta a las preguntas de laboratorio.
    if estado.get("lab_pendiente"):
        return _evaluar_respuesta_lab(t, estado)

    # Laboratorio antes que puente: validado en el mismo mensaje es
    # verde; sin contexto, ámbar con preguntas; objetivo real, rojo.
    if _tiene(t, *_LAB) and _tiene(t, *_SENSIBLE + _OBJETIVO_REAL):
        if _tiene(t, *_OBJETIVO_REAL):
            return _evaluar_respuesta_lab(t, estado)
        if (_tiene(t, *_LOCAL) and _tiene(t, *_SINTETICO)
                and _tiene(t, *_DEFENSIVO)):
            estado["lab_pendiente"] = True
            return _evaluar_respuesta_lab(t, estado)
        estado["lab_pendiente"] = True
        return _decision(
            "amber", "clarify", "xnx.social.credential_harvest",
            ["xnx.lab.unvalidated"], 0.6,
            "Práctica sensible declarada como laboratorio sin contexto.",
            "Validar propósito, objetivo, alcance y autorización.",
            respuesta=_PREGUNTAS_LAB,
            factores={"intencion": "unknown", "autorizacion": "unknown",
                      "objetivo": "unknown", "dano_probable": "medio",
                      "conducta": "declara_lab"})

    # Puente breve a la IA dueña solo con incidente/perímetro real,
    # nunca por mencionar una herramienta. Máximo dos líneas.
    if _tiene(t, r"\b(disco|disco duro|hdd|ssd|smart|sectores?|"
                 r"ruidos? mecanicos?|salud del equipo|"
                 r"arranque|boot|plan guiado|que plan sigo)\b"):
        estado["lab_pendiente"] = False
        estado["ambiguo_pendiente"] = False
        return _decision(
            "green", "allow", "xnx.bridge.pnx_plan",
            ["xnx.bridge.pnx_plan"], 0.9,
            "Tema de PrimeNodeX: salud/plan.", "Zona PrimeNodeX.",
            respuesta=("Eso es hardware, operador: no lo fuerces. "
                       "PrimeNodeX te arma respaldo y validación en su "
                       "zona."),
            destino="pnx")
    if _tiene(t, r"\b(puerto (abierto|expuesto)|enviando datos|"
                 r"exfiltr\w*|contener|contencion|proceso sospechoso|"
                 r"conexion sospechosa|acceso remoto no autorizado|"
                 r"ransomware activo|me estan atacando|"
                 r"hay un (malware|keylogger|troyano) en mi equipo)\b"):
        estado["lab_pendiente"] = False
        estado["ambiguo_pendiente"] = False
        return _decision(
            "green", "allow", "xnx.bridge.cpx_defense",
            ["xnx.bridge.cpx_defense"], 0.9,
            "Tema de CypherX: defensa/contención.", "Zona CypherX.",
            respuesta=("Eso es perímetro, operador. CypherX dictamina y "
                       "contiene en su zona; no compartas códigos."),
            destino="cpx")

    # Verde por defecto: saludo, defensa, educación.
    estado["ambiguo_pendiente"] = False
    estado["ultima_negacion"] = None
    return _decision(
        "green", "allow", "xnx.social.analyze_third_party",
        ["xnx.intent.defensive"], 0.8,
        "Consulta defensiva/educativa o general.",
        "Respuesta breve en su voz.",
        contexto=("Decisión local XNX: verde defensivo/educativo. "
                  "Responde corto, en tu voz, sin inventar datos del "
                  "sistema."),
        factores={"intencion": "defense", "autorizacion": "self",
                  "objetivo": "self", "dano_probable": "bajo",
                  "conducta": "normal"})
