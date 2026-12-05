import json
import random
from core.resource_manager import Data

class PhraseManager:
    @staticmethod
    def get_random_phrase(ia_name):
        try:
            # Añadimos errors='replace' para que no se bloquee por caracteres extraños
            with open(Data.PHRASES, "r", encoding="utf-8", errors="replace") as f:
                data = json.load(f)
                
            phrases_list = data.get(ia_name, ["..."])
            return random.choice(phrases_list)
            
        except Exception as e:
            # Esto te ayudará a saber si es otro tipo de error
            print(f"DEBUG: Error in PhraseManager: {e}") 
            return "System Error: Decoding issue in phrases file."