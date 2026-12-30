# core/social_shield.py
import re
from dataclasses import dataclass, field

@dataclass
class ExpedienteMensaje:
    canal: str
    remitente: str
    nivel_escalera: int          # 0 (Limpio) a 3 (Ingeniería Social Crítica)
    senales_detectadas: list = field(default_factory=list)
    resumen_trinidad: dict = field(default_factory=dict)
    estado: str = "PENDIENTE_CIPHERWOLF"
    decision_operador: str = None

class CerberusSocialShield:
    """
    Aduana de mensajes entrantes con permiso explícito del usuario (Opt-in).
    Aplica la escalera de detección de XentinelX y detiene toda acción
    hasta recibir el veredicto manual de CipherWolf.
    """

    # Escalera progresiva de XentinelX (de señales sutiles a manipulación directa)
    ESCALERA_XNX = {
        1: [  # Nivel 1: Sondas suaves / urgencia artificial
            r"\b(urgente|inmediato|hoy mismo|último aviso|expira en)\b",
            r"(bit\.ly|tinyurl\.com|t\.co|cutt\.ly)",
        ],
        2: [  # Nivel 2: Pretexto / suplantación de autoridad o soporte
            r"\b(soporte técnico|verificar tu cuenta|actividad sospechosa|factura pendiente)\b",
            r"\b(haz clic aquí|inicia sesión para confirmar|actualiza tus datos)\b",
        ],
        3: [  # Nivel 3: Extracción de credenciales, códigos 2FA o ingeniería social directa
            r"\b(código de verificación|sms|token|contraseña|nip|pin|seed phrase)\b",
            r"\b(no le digas a nadie|confidencial|transferencia inmediata)\b",
        ],
    }

    def __init__(self, canales_autorizados: set = None):
        # Por defecto NINGÚN canal tiene permiso hasta que el usuario lo active
        self.canales_autorizados = canales_autorizados or set()
        self.bandeja_pendiente: list[ExpedienteMensaje] = []
        self._reglas = {
            nivel: [re.compile(p, re.IGNORECASE) for p in patrones]
            for nivel, patrones in self.ESCALERA_XNX.items()
        }

    def configurar_permiso_canal(self, canal: str, permitido: bool):
        """El usuario decide explícitamente qué fuentes puede auditar Cerberus."""
        c = canal.lower().strip()
        if permitido:
            self.canales_autorizados.add(c)
        else:
            self.canales_autorizados.discard(c)

    def inspeccionar_mensaje(self, canal: str, remitente: str, contenido: str, agentes_fn: dict = None) -> dict:
        c = canal.lower().strip()

        # 1. Freno de Privacidad de Cerberus
        if c not in self.canales_autorizados:
            return {
                "permitido": False,
                "estado": "bloqueo",
                "motivo": f"CERBERUS PRIVACY LOCK: Canal '{c}' no autorizado por el usuario."
            }

        # 2. Evaluación en Escalera de XentinelX
        nivel_max = 0
        hallazgos = []
        for nivel, regex_list in self._reglas.items():
            for rx in regex_list:
                match = rx.search(contenido)
                if match:
                    nivel_max = max(nivel_max, nivel)
                    hallazgos.append(f"[N{nivel}] Patrón detectado: '{match.group(0)}'")

        # Si el mensaje es completamente benigno (Nivel 0)
        if nivel_max == 0:
            return {
                "permitido": True,
                "estado": "reposo",
                "nivel": 0,
                "motivo": "Mensaje sin indicadores de ingeniería social."
            }

        # 3. Si hay sospecha (Nivel 1 a 3), se recaba apoyo de la Trinidad SIN ejecutar acciones
        apoyo_ia = {}
        if agentes_fn:
            # Se pasa el texto sanitizado para que PNX, XNX y CPX te den su opinión técnica
            prompt_analisis = (
                f"Analiza riesgo de ingeniería social (Nivel {nivel_max}/3) en mensaje de {c}: "
                f"{contenido[:300]}"
            )
            for nombre, fn in agentes_fn.items():
                try:
                    apoyo_ia[nombre.upper()] = fn(prompt_analisis)
                except Exception as e:
                    apoyo_ia[nombre.upper()] = {"argumento": f"No disponible ({e})"}

        # 4. Cerberus congela el caso y exige intervención de CipherWolf
        expediente = ExpedienteMensaje(
            canal=c,
            remitente=remitente,
            nivel_escalera=nivel_max,
            senales_detectadas=hallazgos,
            resumen_trinidad=apoyo_ia,
            estado="PENDIENTE_CIPHERWOLF"
        )
        self.bandeja_pendiente.append(expediente)

        return {
            "permitido": True,
            "estado": "cuarentena",   # Pone el ojo CerberusDaemon en Ámbar (#FFB020)
            "nivel": nivel_max,
            "expediente": expediente,
            "motivo": f"ALERTA ESCALERA N{nivel_max}: Caso congelado. Esperando veredicto de CipherWolf."
        }

    def resolver_por_cipherwolf(self, indice: int, decision: str) -> ExpedienteMensaje:
        """Único método autorizado para cerrar un caso pendiente (solo operador humano)."""
        exp = self.bandeja_pendiente[indice]
        exp.decision_operador = decision.upper()  # "SEGURO", "BLOQUEAR_REMITENTE", "CUARENTENA"
        exp.estado = "RESUELTO_POR_OPERADOR"
        return exp
