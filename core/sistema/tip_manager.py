"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     tip_manager.py
@Description: Gestor de consejos de seguridad sin repetición
============================================================
"""
import json
import random
from core.sistema.resource_manager import Data


class TipManager:
    _pool: list[str] = []
    _last_tip: str | None = None

    @classmethod
    def _refill_pool(cls) -> None:
        with open(Data.NETWORK_TIPS, "r", encoding="utf-8") as f:
            data = json.load(f)
            tips_list = data.get("tips", ["Mantén el sistema actualizado."])

        cls._pool = list(tips_list)
        random.shuffle(cls._pool)

        # Evita que el primer tip de la nueva ronda sea igual al último de la anterior
        if len(cls._pool) > 1 and cls._pool[-1] == cls._last_tip:
            cls._pool[0], cls._pool[-1] = cls._pool[-1], cls._pool[0]

    @classmethod
    def get_random_tip(cls) -> str:
        try:
            if not cls._pool:
                cls._refill_pool()

            tip = cls._pool.pop()
            cls._last_tip = tip
            return tip
        except Exception:
            return "System: Error loading security tips."

def get_random_tip() -> str:
    return TipManager.get_random_tip()
