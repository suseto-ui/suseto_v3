import re
from PIL import Image
from pyzbar.pyzbar import decode
import numpy as np
from app.models.core import SemanticMask

class SemanticParser:
    """Dynamická vrstva pro sémantický rozklad využívající databázové masky s pojmenovanými Regex skupinami."""

    @staticmethod
    def analyze(raw_text):
        try:
            # Načtení všech aktivních masek z databáze
            active_masks = SemanticMask.query.filter_by(is_active=True).all()
        except Exception:
            # Fallback (ochrana proti pádu aplikace, pokud tabulka ještě neexistuje nebo je DB zamčená)
            active_masks = []

        for mask in active_masks:
            try:
                # Kontrola shody textu s Regex maskou
                match = re.match(mask.regex_pattern, raw_text)
                if match:
                    # groupdict() získá slovník definovaných jmen a jejich zachycených hodnot
                    parsed_data = match.groupdict()

                    # Pokud by maska neobsahovala pojmenované skupiny, vytvoříme generický výstup indexů
                    if not parsed_data:
                        parsed_data = {f"Atribut {i+1}": val for i, val in enumerate(match.groups())}

                    return {
                        "is_semantic": True,
                        "type": mask.name,
                        "parsed": parsed_data
                    }
            except re.error:
                # Bezpečné přeskočení masky, pokud obsahuje syntaktickou chybu v Regexu
                continue

        return {"is_semantic": False}
class BaseDecoder:
    def process(self, image_path):
        raise NotImplementedError("Subclass must implement abstract method")


class StandardDecoder(BaseDecoder):
    """Režim A: Rychlé dekódování a Sémantická analýza."""
    def process(self, image_path):
        try:
            image = Image.open(image_path).convert('L')
        except Exception:
            return {"status": "error", "message": "Nelze načíst obrázek k analýze."}

        decoded_objects = decode(image)
        if not decoded_objects:
            return {"status": "error", "message": "Žádný čitelný kód nenalezen."}

        results = []
        for obj in decoded_objects:
            raw_text = obj.data.decode("utf-8")

            # Spuštění sémantického rozkladu
            semantic_data = SemanticParser.analyze(raw_text)

            results.append({
                "type": obj.type,
                "data": raw_text,
                "semantic": semantic_data,
                "rect": {
                    "left": obj.rect.left, "top": obj.rect.top,
                    "width": obj.rect.width, "height": obj.rect.height
                }
            })
        return {"status": "success", "engine": "Standard + Semantic", "data": results}


class InteractiveDecoder(BaseDecoder):
    """Režim B: Analýza surových obrazových dat (Entropie)."""
    def process(self, image_path):
        try:
            image = Image.open(image_path).convert('L')
            img_array = np.array(image)
        except Exception:
            return {"status": "error", "message": "Nelze načíst obrázek k analýze."}

        hist, _ = np.histogram(img_array.flatten(), bins=256, range=[0,256])
        hist_prob = hist / hist.sum()
        hist_prob = hist_prob[hist_prob > 0]
        img_entropy = -np.sum(hist_prob * np.log2(hist_prob))

        return {
            "status": "success",
            "engine": "Interactive",
            "data": "Surová data obrazu analyzována.",
            "metrics": {"global_entropy": round(float(img_entropy), 4)}
        }


class DecoderFactory:
    @staticmethod
    def get_decoder(mode):
        if mode == 'interactive':
            return InteractiveDecoder()
        return StandardDecoder()