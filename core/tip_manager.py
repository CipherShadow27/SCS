"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     resource_manager.py
@Description: 
============================================================
"""
import json
import random
from core.resource_manager import Data

class TipManager:
    @staticmethod
    def get_random_tip():
        try:
            with open(Data.NETWORK_TIPS, "r", encoding="utf-8") as f:
                tips = json.load(f)
                tips_list = tips.get("tips", ["Mantén el sistema actualizado."])
                return random.choice(tips_list)
        except Exception as e:
            return "System: Error loading security tips."