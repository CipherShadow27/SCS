"""
============================================================
BIGSHADOW LABS | CerberOX
------------------------------------------------------------
Module:  CerberOX Engine
Version: 0.1.0-beta
------------------------------------------------------------
@Author:  CypherWolf
@Module:  veil_decrypt
@Description: Asi como nuestros hermanos  aullan para solicitar 
ayuda,  cerberus solo susura glitch y Cypher es el unico que 
puede interpretar cuando los demas solo escuchan estatica.
============================================================
"""
# core/GlitchVeiLoop.py
import io
import math
import random
import struct
import subprocess
import threading
import wave

class GlitchVeiLoop:
    """Sintetizador de efectos de audio tácticos para CerberusDaemon."""

    def __init__(self, habilitado=True, volumen=0.25):
        self.habilitado = habilitado
        self.volumen = max(0.0, min(1.0, volumen))
        self._cache = {}
        self._generar_bancos()

    def _crear_wav_bytes(self, muestras: list, sample_rate=22050) -> bytes:
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            frames = b"".join(
                struct.pack("<h", int(max(-1.0, min(1.0, m)) * 32767 * self.volumen))
                for m in muestras
            )
            wf.writeframes(frames)
        return buf.getvalue()

    def _generar_bancos(self):
        sr = 22050

        # 1. SERVO: cierre/apertura de diafragma al auditar cambio de guardia
        n_servo = int(sr * 0.16)
        m_servo = [
            math.sin(2 * math.pi * (140 + 180 * (i / n_servo)) * (i / sr))
            * math.sin(math.pi * (i / n_servo))
            for i in range(n_servo)
        ]
        self._cache["servo"] = self._crear_wav_bytes(m_servo, sr)

        # 2. LOCK: confirmación de fijación de objetivo (TARGET LOCKED)
        n_lock = int(sr * 0.12)
        m_lock = []
        for i in range(n_lock):
            t = i / sr
            env = 1.0 if (t < 0.045 or t > 0.075) else 0.0
            m_lock.append(math.sin(2 * math.pi * 1150 * t) * env * 0.8)
        self._cache["lock"] = self._crear_wav_bytes(m_lock, sr)

        # 3. GLITCH: anomalía o interferencia detectada por el demonio
        n_glitch = int(sr * 0.14)
        m_glitch = [
            random.uniform(-0.9, 0.9) * (1.0 - i / n_glitch)
            if (i // 120) % 2 == 0 else math.sin(2 * math.pi * 90 * (i / sr))
            for i in range(n_glitch)
        ]
        self._cache["glitch"] = self._crear_wav_bytes(m_glitch, sr)

        # 4. ALERT: violación de integridad o amenaza crítica
        n_alert = int(sr * 0.28)
        m_alert = []
        for i in range(n_alert):
            t = i / sr
            pulso = 1.0 if (t < 0.11 or (0.15 < t < 0.26)) else 0.0
            onda = math.sin(2 * math.pi * 220 * t) + 0.4 * math.sin(2 * math.pi * 440 * t)
            m_alert.append(onda * 0.6 * pulso)
        self._cache["alert"] = self._crear_wav_bytes(m_alert, sr)

    def play(self, nombre: str):
        if not self.habilitado or nombre not in self._cache:
            return
        datos_wav = self._cache[nombre]
        threading.Thread(target=self._reproducir_linux, args=(datos_wav,), daemon=True).start()

    @staticmethod
    def _reproducir_linux(datos_wav: bytes):
        for cmd in (["paplay"], ["aplay", "-q", "-"]):
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                proc.communicate(input=datos_wav, timeout=1.5)
                if proc.returncode == 0:
                    break
            except Exception:
                continue
