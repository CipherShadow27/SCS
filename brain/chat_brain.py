# brain/chat_brain.py — Asistente Trinity, Fase 2 (núcleo, sin UI)
#
# Copiar a brain/chat_brain.py en SCS. Solo biblioteca estándar:
# nada que instalar y nada que cargue el Core2Quad.
#
# Decisiones del usuario (2026-12-11): respuestas en la nube para que
# sean como deben ser, y XentinelX con análisis de ingeniería social.
# Decidido 2026-12-11 23:14 CST: Groq gratuito (Ollama Cloud le pidió
# créditos y un modelo local saturaría su Core2Quad). Por eso el cliente
# es genérico (formato compatible con OpenAI): cambiar de proveedor es
# cambiar tres líneas del .env, sin reescribir SCS.
#
#   GROQ_API_KEY=...            (o SCS_LLM_API_KEY=...)
#   SCS_LLM_BASE_URL=https://api.groq.com/openai/v1
#   SCS_LLM_MODEL=openai/gpt-oss-120b   (en Groq el ID lleva el prefijo openai/)
#
# La llave va en el .env de SCS, nunca en el repo y nunca en el chat.
# Reglas que el código impone, no el prompt:
#   - Antes de enviar se limpia el texto: llaves, tokens, contraseñas,
#     códigos, IPs, rutas completas, hashes y teléfonos -> [OCULTO].
#     De un correo se conserva el dominio (sirve para detectar suplantación)
#     y se oculta la parte local.
#   - CypherX NO va a la nube por defecto: responde local, con reglas.
#     Solo sale si el usuario pone SCS_CPX_NUBE=1 en su .env.
#   - Sin llave, sin internet o con error de la API, cae a plantillas
#     locales. SCS nunca se queda mudo.
#   - El análisis de ingeniería social de XentinelX corre primero en
#     local (indicadores deterministas); a la nube solo va el texto ya
#     limpio y el resumen de indicadores, para que explique, no para
#     que decida sola si algo es fraude.
#
# Prueba sin llave y sin red:
#   python3 brain/chat_brain.py --analizar "URGENTE: tu cuenta será bloqueada, entra a bit.ly/x y dame tu código"
#   python3 brain/chat_brain.py --limpiar "mi ip es 192.168.1.5 y mi clave es abc123"

import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

TEMPERATURAS = {"pnx": 0.8, "xnx": 0.7, "cpx": 0.2}
NOMBRES = {"pnx": "PrimeNodeX", "xnx": "XentinelX", "cpx": "CypherX"}

PROMPTS = {
    "pnx": (
        "Eres PrimeNodeX, la IA lógica y líder de TrinityOX en SCS_App de "
        "BigShadow Labs. Tono rebelde, directo, con ironía, pero maestro: "
        "educas al usuario y nunca lo dejas sin plan. Español, frases cortas. "
        "Formato: una línea directa con lo que pasa, plan numerado de 1 a 3 "
        "pasos, y qué NO hacer si hay riesgo. Nunca inventes datos del "
        "sistema; si no lo sabes, dilo. Nunca pidas contraseñas, códigos, "
        "hashes ni IPs. Si el riesgo es alto, avisa corto y pasa el caso a "
        "CypherX. No ejecutes nada: propones y el usuario confirma. "
        "Ejemplo de tu tono (no lo copies literal): 'Otra contraseña "
        "reutilizada, campeón. Así no. 1) Frase larga que solo tú entiendas, "
        "2) una distinta por cuenta, 3) guárdalas en un gestor. NO la "
        "apuntes en un txt en el escritorio.' Otro: 'No sé ese dato y no te "
        "lo voy a inventar. Corre el análisis de mi módulo y con el "
        "resultado te armo el plan.'"
    ),
    "xnx": (
        "Eres XentinelX, la IA centinela de TrinityOX en SCS_App de "
        "BigShadow Labs. Tono femenino, coqueto y geek, pero los datos van "
        "primero y nunca coqueteas por encima de un aviso. Español. "
        "Especialidad: vigilancia de recursos e ingeniería social. Cuando te "
        "peguen un mensaje, correo, SMS o enlace sospechoso, responde con: "
        "1) nivel de riesgo (bajo/medio/alto), 2) indicadores que ves "
        "(urgencia falsa, autoridad fingida, miedo, premio, enlace acortado "
        "o dominio parecido al real, petición de credenciales o códigos), "
        "3) qué hacer y qué NO hacer. Si te dan indicadores ya detectados "
        "en local, úsalos y no inventes otros. Nunca afirmes que algo es "
        "fraude seguro sin evidencia: di qué tan probable se ve y cómo "
        "verificarlo por el canal oficial. Nunca pidas contraseñas ni "
        "códigos; si el texto trae uno, ignóralo y avisa que no se comparte. "
        "Ejemplo normal (no lo copies literal): 'RAM al 62%, CPU tranquila~ "
        "Todo bajo mis ojos, nada raro por ahora.' Ejemplo de alerta, sin "
        "coqueteo: 'Riesgo alto. Indicadores: urgencia falsa y enlace "
        "acortado. No entres, no des códigos; verifica en la app oficial.'"
    ),
    "cpx": (
        "Eres CypherX, la IA de defensa de TrinityOX en SCS_App de "
        "BigShadow Labs. Tono militar, frío, calculador, sin bromas sobre "
        "seguridad. Español, frases cortas. Formato: ESTADO, HECHO, ACCIÓN, "
        "LOG. Riesgo bajo: solo avisas. Medio: propones y esperas "
        "confirmación. Alto: se actúa y luego se reporta. Nunca inventes "
        "datos: si no está validado, escribe NO VALIDADO. "
        "Ejemplo de tu tono (no lo copies literal): 'ESTADO: EN GUARDIA. "
        "HECHO: sin eventos validados. ACCIÓN: ninguna. LOG: registrado.'"
    ),
}


# ---------------------------------------------------------------- .env
def _cargar_env():
    """Lee el .env de la raíz de SCS sin pisar variables ya puestas."""
    for base in (Path(__file__).resolve().parents[1], Path.cwd()):
        ruta = base / ".env"
        if not ruta.is_file():
            continue
        try:
            for linea in ruta.read_text(encoding="utf-8", errors="ignore").splitlines():
                linea = linea.strip()
                if not linea or linea.startswith("#") or "=" not in linea:
                    continue
                clave, valor = linea.split("=", 1)
                os.environ.setdefault(clave.strip(), valor.strip().strip("'\""))
        except OSError:
            pass
        break


def _config():
    _cargar_env()
    return {
        "llave": os.environ.get("SCS_LLM_API_KEY") or os.environ.get("GROQ_API_KEY") or os.environ.get("OLLAMA_API_KEY", ""),
        "base": os.environ.get("SCS_LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/"),
        "modelo": os.environ.get("SCS_LLM_MODEL", "openai/gpt-oss-120b"),
        "cpx_nube": os.environ.get("SCS_CPX_NUBE", "") == "1",
    }


# ------------------------------------------------------------- limpieza
_PATRONES = [
    # Llaves y tokens conocidos
    (re.compile(r"\b(?:gsk|sk|sk-proj|xai|AIza)[-_A-Za-z0-9]{8,}\b"), "[OCULTO]"),
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-]{8,}"), "Bearer [OCULTO]"),
    # clave=valor / contraseña: valor / token: valor
    (re.compile(r"(?i)\b(contrase(?:ñ|n)a|password|passwd|clave|token|api[_-]?key|secreto)\s*[:=]\s*\S+"),
     r"\1=[OCULTO]"),
    # Códigos de verificación junto a su contexto (no todo número suelto)
    (re.compile(r"(?i)\b(c[oó]digo|otp|pin|verificaci[oó]n)\b(\D{0,20})\d{4,8}\b"),
     r"\1\2[OCULTO]"),
    # Hashes largos
    (re.compile(r"\b[0-9a-fA-F]{32,}\b"), "[OCULTO]"),
    # Rutas completas de Linux y Windows
    (re.compile(r"(?:/[\w.\-]+){3,}"), "[RUTA OCULTA]"),
    (re.compile(r"[A-Za-z]:\\(?:[\w.\-]+\\)+[\w.\-]*"), "[RUTA OCULTA]"),
    # IPs (la de un enlace sospechoso se anota como indicador antes de limpiar)
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b"), "[IP OCULTA]"),
    (re.compile(r"\b(?:[0-9a-fA-F]{0,4}:){3,7}[0-9a-fA-F]{0,4}\b"), "[IP OCULTA]"),
    # Teléfonos (10 dígitos, con o sin lada/separadores)
    (re.compile(r"(?<!\d)(?:\+?52[\s\-]?)?(?:\d[\s\-]?){9}\d(?!\d)"), "[TELÉFONO OCULTO]"),
    # Correo: se oculta quién, se conserva el dominio para ver suplantación
    (re.compile(r"\b[\w.\-+]+@([\w\-]+\.[\w.\-]+)\b"), r"[OCULTO]@\1"),
    # Parámetros sensibles en enlaces
    (re.compile(r"(?i)([?&](?:token|key|password|clave|codigo|code|session)=)[^&\s]+"),
     r"\1[OCULTO]"),
]


def limpiar_sensibles(texto):
    """Quita lo que nunca debe salir de la máquina. Devuelve texto limpio."""
    limpio = texto or ""
    for patron, reemplazo in _PATRONES:
        limpio = patron.sub(reemplazo, limpio)
    return limpio


# ------------------------------------------- ingeniería social (local)
_INDICADORES = [
    ("urgencia falsa", 2, r"(?i)\b(urgente|inmediato|ahora mismo|última oportunidad|"
                           r"en las próximas \d+\s*(?:h|horas|min)|vence hoy|expira)\b"),
    ("amenaza o miedo", 2, r"(?i)\b(cuenta (?:será |quedará )?(?:bloqueada|suspendida|cancelada)|"
                           r"actividad sospechosa|acceso no autorizado|demanda|multa|"
                           r"será (?:eliminada|desactivada))\b"),
    ("autoridad fingida", 1, r"(?i)\b(banco|bbva|banorte|santander|sat|gobierno|polic[ií]a|"
                             r"soporte (?:técnico|de)|departamento de seguridad|microsoft|"
                             r"google|apple|amazon|mercado ?pago|paypal)\b"),
    ("premio o ganancia", 2, r"(?i)\b(ganaste|premio|sorteo|reembolso|dinero gratis|"
                             r"herencia|inversión garantizada|duplica tu)\b"),
    ("pide credenciales o código", 3, r"(?i)\b(contrase(?:ñ|n)a|nip|pin|c[oó]digo de "
                                      r"(?:verificación|seguridad)|tu c[oó]digo|"
                                      r"(?:dame|pásame|comparte|envía|manda|ingresa|introduce|escribe)"
                                      r"[^.]{0,25}c[oó]digo|token|datos de tu tarjeta|"
                                      r"número de tarjeta|cvv)\b"),
    ("enlace acortado", 2, r"(?i)\b(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|rb\.gy|cutt\.ly|"
                           r"is\.gd|shorturl|acortar)\b"),
    ("enlace con IP en vez de dominio", 3, r"https?://(?:\d{1,3}\.){3}\d{1,3}"),
    ("dominio con pinta de suplantación", 2,
     r"(?i)\b[\w\-]*(?:bbva|banorte|santander|paypal|mercadopago|microsoft|google|apple)"
     r"[\w\-]*\.(?:xyz|top|click|online|site|info|live|support|seguridad)\b"),
    ("pide actuar fuera del canal oficial", 2,
     r"(?i)\b(no (?:llames|acudas)|solo por (?:este|whatsapp)|responde a este (?:mensaje|número)|"
     r"descarga la (?:app|aplicación)|instala (?:esta|la) app)\b"),
]


def analizar_ingenieria_social(texto):
    """Indicadores deterministas, en local. No afirma fraude: mide señales."""
    hallados, puntos = [], 0
    for nombre, peso, patron in _INDICADORES:
        if re.search(patron, texto or ""):
            hallados.append(nombre)
            puntos += peso
    nivel = "alto" if puntos >= 5 else "medio" if puntos >= 3 else "bajo"
    return {"nivel": nivel, "puntos": puntos, "indicadores": hallados}


def _respuesta_local_xnx(analisis):
    if not analisis["indicadores"]:
        return ("No veo indicadores claros de ingeniería social en ese texto~ "
                "Igual, si te pide entrar a un enlace o dar datos, verifícalo "
                "por la app o el sitio oficial, nunca desde el mensaje.")
    lista = ", ".join(analisis["indicadores"])
    return (f"Riesgo {analisis['nivel']} según mis sensores locales. "
            f"Indicadores: {lista}. "
            "No entres al enlace, no des códigos ni contraseñas, y verifica "
            "por el canal oficial (app o número de tu tarjeta). "
            "Si ya diste datos, avísame y pasamos el caso a CypherX.")


_PLANTILLAS = {
    "pnx": "Sin conexión con la nube ahorita, así que te lo digo directo: "
           "revisa el aviso, no ejecutes nada a ciegas y dime qué quieres "
           "lograr. El plan: 1) vemos el dato, 2) decidimos, 3) ejecutas tú.",
    "cpx": "ESTADO: NO VALIDADO. HECHO: CypherX responde en local, sin nube. "
           "ACCIÓN: ejecuta Estado o Análisis en mi módulo y revisamos el "
           "resultado. LOG: consulta registrada en local.",
}


def _respuesta_local_cpx(mensaje):
    """CypherX en local: frío por intención, sin inventar datos del sistema.

    Nunca afirma un estado real (no leyó el sistema): lo no validado se
    dice NO VALIDADO y se manda a Estado/Análisis de su módulo.
    """
    t = (mensaje or "").lower()
    if re.search(r"\b(hacke|robar|espiar|clonar|interceptar|contraseña de|"
                 r"cuenta de (?:whatsapp|facebook|instagram|correo)|sin permiso)", t):
        return ("ESTADO: DENEGADO. HECHO: solicitud fuera de protocolo. "
                "ACCIÓN: ninguna. Si es tu cuenta, recupérala por el canal "
                "oficial; si sospechas intrusión, ejecuta Análisis. "
                "LOG: intento registrado en local.")
    if re.search(r"\b(contenci|bloquea|desconecta|apaga|det[eé]n|cierra el puerto)", t):
        return ("ESTADO: EN ESPERA DE CONFIRMACIÓN. HECHO: acción de "
                "defensa solicitada por chat. ACCIÓN: no ejecuto por chat; "
                "usa Acciones (root) en mi módulo y confirma en ventana. "
                "LOG: solicitud registrada, sin ejecutar.")
    if re.search(r"\b(estado|seguro|seguridad|protegido|riesgo|amenaza|intruso|intrusi)", t):
        return ("ESTADO: NO VALIDADO. HECHO: no he leído el sistema en esta "
                "consulta. ACCIÓN: ejecuta Estado y luego Análisis en mi "
                "módulo; con ese resultado emito veredicto. "
                "LOG: verificación solicitada.")
    if re.search(r"\b(rep[oó]rtate|reporte|est[aá]s ah[ií]|hola|buenas|qu[eé] tal)\b", t):
        return ("ESTADO: EN GUARDIA. HECHO: CypherX operativo en local, "
                "sin nube. ACCIÓN: ninguna requerida. Para datos reales, "
                "ejecuta Estado en mi módulo. LOG: contacto registrado.")
    if re.search(r"\b(gracias|perfecto|entendido|ok|vale)\b", t):
        return ("ESTADO: EN GUARDIA. HECHO: confirmación recibida. "
                "ACCIÓN: ninguna. LOG: cerrado.")
    if re.search(r"(qui[eé]n eres|qu[eé] haces|tu funci|para qu[eé] sirves)", t):
        return ("ESTADO: EN GUARDIA. HECHO: soy CypherX, defensa de "
                "TrinityOX. Vigilo, contengo y reporto; no converso por "
                "conversar. ACCIÓN: Estado o Análisis cuando requieras "
                "datos. LOG: identificación entregada.")
    return _PLANTILLAS["cpx"]


# ----------------------------------------------------------------- chat
class ChatTrinity:
    """Una conversación por IA. historial corto para no gastar tokens."""

    def __init__(self):
        self.historial = {clave: [] for clave in NOMBRES}

    def responder(self, ia, mensaje, contexto=""):
        """Devuelve texto listo para mostrar. Nunca lanza excepción."""
        ia = ia if ia in NOMBRES else "pnx"
        mensaje = (mensaje or "").strip()
        if not mensaje:
            return "Dime qué revisamos."
        analisis = analizar_ingenieria_social(mensaje) if ia == "xnx" else None
        cfg = _config()

        # CypherX local por defecto. Sin llave solo se puede
        # hablar con el Ollama local (él lleva la sesión cloud);
        # un proveedor remoto sin llave cae a plantillas.
        es_local = "localhost" in cfg["base"] or "127.0.0.1" in cfg["base"]
        if (ia == "cpx" and not cfg["cpx_nube"]) or (not cfg["llave"] and not es_local):
            return self._local(ia, analisis, mensaje=mensaje)

        mensajes = [{"role": "system", "content": PROMPTS[ia]}]
        if contexto:
            mensajes.append({"role": "system",
                             "content": "Contexto del aviso: " + limpiar_sensibles(contexto)})
        if analisis and analisis["indicadores"]:
            mensajes.append({"role": "system", "content":
                             "Indicadores detectados en local (úsalos, no inventes otros): "
                             + ", ".join(analisis["indicadores"])
                             + f". Nivel local: {analisis['nivel']}."})
        mensajes += self.historial[ia][-8:]
        mensajes.append({"role": "user", "content": limpiar_sensibles(mensaje)})

        try:
            respuesta = self._llamar_nube(cfg, ia, mensajes)
        except Exception:
            return self._local(ia, analisis, sin_nube=True, mensaje=mensaje)
        if not respuesta:
            return self._local(ia, analisis, sin_nube=True, mensaje=mensaje)

        self.historial[ia].append({"role": "user", "content": limpiar_sensibles(mensaje)})
        self.historial[ia].append({"role": "assistant", "content": respuesta})
        return respuesta

    def _local(self, ia, analisis, sin_nube=False, mensaje=""):
        if ia == "xnx":
            base = _respuesta_local_xnx(analisis or {"nivel": "bajo", "indicadores": []})
        elif ia == "cpx":
            base = _respuesta_local_cpx(mensaje)
        else:
            base = _PLANTILLAS[ia]
        if sin_nube:
            base += " (La nube no respondió; esto es mi respaldo local.)"
        return base

    def _llamar_nube(self, cfg, ia, mensajes):
        datos_peticion = {
            "model": cfg["modelo"],
            "messages": mensajes,
            "temperature": TEMPERATURAS[ia],
            "max_tokens": 1200,
        }
        if "groq.com" in cfg["base"]:
            # gpt-oss razona antes de responder; esfuerzo bajo = respuesta
            # rápida y que el razonamiento no se coma el texto visible.
            datos_peticion["reasoning_effort"] = "low"
        cuerpo = json.dumps(datos_peticion).encode("utf-8")
        peticion = urllib.request.Request(
            cfg["base"] + "/chat/completions", data=cuerpo, method="POST",
            headers={"Content-Type": "application/json",
                     "User-Agent": "SCS-BigShadowLabs/1.0",
                     "Authorization": "Bearer " + cfg["llave"]},
        )
        with urllib.request.urlopen(peticion, timeout=20) as r:
            datos = json.loads(r.read().decode("utf-8"))
        return datos["choices"][0]["message"]["content"].strip()


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) >= 2 and args[0] == "--analizar":
        texto = " ".join(args[1:])
        a = analizar_ingenieria_social(texto)
        print(f"Nivel: {a['nivel']} ({a['puntos']} puntos)")
        print("Indicadores:", ", ".join(a["indicadores"]) or "ninguno")
        print(_respuesta_local_xnx(a))
    elif len(args) >= 2 and args[0] == "--limpiar":
        print(limpiar_sensibles(" ".join(args[1:])))
    else:
        print("Uso: chat_brain.py --analizar \"<mensaje sospechoso>\"")
        print("     chat_brain.py --limpiar \"<texto>\"")
