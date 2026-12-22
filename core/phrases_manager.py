"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  TrinityOX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     phrases_manager.py
@Description: Gestor de frases por IA sin repetición
============================================================
"""
import json
import random
from core.resource_manager import Data


class PhraseManager:
    _pools: dict[str, list[str]] = {}
    _last_phrase: dict[str, str] = {}

    _ALIAS = {
        "pnx": "PrimeNodeX",
        "pri": "PrimeNodeX",
        "primenodex": "PrimeNodeX",
        "xnx": "XentinelX",
        "xen": "XentinelX",
        "xentinelx": "XentinelX",
        "cpx": "CypherX",
        "cyp": "CypherX",
        "cypherx": "CypherX",
    }

    @classmethod
    def _normalizar_ia(cls, ia_name: str) -> str:
        clave = (ia_name or "").strip()
        return cls._ALIAS.get(clave.lower(), clave)

    @classmethod
    def _refill_pool(cls, ia_key: str) -> None:
        with open(Data.PHRASES, "r", encoding="utf-8", errors="replace") as f:
            data = json.load(f)

        if ia_key.lower() in ("trinity", "genesis", "génesis"):
            phrases_list = (
                data.get("PrimeNodeX", [])
                + data.get("XentinelX", [])
                + data.get("CypherX", [])
            ) or ["..."]
        else:
            phrases_list = data.get(ia_key, ["..."])

        pool = list(phrases_list)
        random.shuffle(pool)

        ultima = cls._last_phrase.get(ia_key)
        if len(pool) > 1 and pool[-1] == ultima:
            pool[0], pool[-1] = pool[-1], pool[0]

        cls._pools[ia_key] = pool

    @classmethod
    def get_random_phrase(cls, ia_name: str) -> str:
        try:
            ia_key = cls._normalizar_ia(ia_name)
            if not cls._pools.get(ia_key):
                cls._refill_pool(ia_key)

            frase = cls._pools[ia_key].pop()
            cls._last_phrase[ia_key] = frase
            return frase

        except Exception as e:
            print(f"DEBUG: Error in PhraseManager: {e}")
            return "System Error: Decoding issue in phrases file."
