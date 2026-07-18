# high_scores.py
# Sistema de high scores local

import json
import os
from datetime import datetime
from utilidades import get_asset_path, get_user_data_path


class SistemaHighScores:
    """Sistema para gestionar high scores locales."""
    
    def __init__(self, max_scores=10):
        self.max_scores = max_scores
        self.scores = []
        self.archivo = get_user_data_path("high_scores.json")
        self.cargar()
    
    def _sanitizar_scores(self, datos):
        """Valida y limpia una lista de scores cargada desde disco.

        Garantiza que self.scores sea siempre una lista de dicts con
        puntos/nivel enteros >= 0, descartando entradas corruptas y
        conservando solo los mejores ``max_scores``."""
        if not isinstance(datos, list):
            return []
        limpios = []
        for s in datos:
            if not isinstance(s, dict):
                continue
            p = s.get("puntos")
            n = s.get("nivel")
            if not isinstance(p, (int, float)) or not isinstance(n, (int, float)):
                continue
            limpios.append({
                "puntos": max(0, int(p)),
                "nivel": max(0, int(n)),
                "fecha": str(s.get("fecha", ""))[:32],
            })
        limpios.sort(key=lambda x: x["puntos"], reverse=True)
        return limpios[:self.max_scores]

    def agregar_score(self, puntos, nivel):
        """Agrega un nuevo score a la tabla."""
        try:
            puntos = max(0, int(puntos))
            nivel = max(0, int(nivel))
        except (TypeError, ValueError):
            return None
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        nuevo_score = {
            "puntos": puntos,
            "nivel": nivel,
            "fecha": fecha
        }
        
        self.scores.append(nuevo_score)
        # Ordenar por puntos descendente
        self.scores.sort(key=lambda x: x["puntos"], reverse=True)
        # Mantener solo los mejores scores
        self.scores = self.scores[:self.max_scores]
        
        self.guardar()
        return self.obtener_posicion(nuevo_score)
    
    def obtener_posicion(self, score):
        """Retorna la posición de un score en la tabla (1-indexado)."""
        try:
            return self.scores.index(score) + 1
        except ValueError:
            return None
    
    def obtener_mejor_score(self):
        """Retorna el mejor score."""
        return self.scores[0] if self.scores else None
    
    def obtener_top_scores(self, cantidad=5):
        """Retorna los top N scores."""
        return self.scores[:cantidad]
    
    def guardar(self):
        """Guarda los scores en un archivo JSON."""
        try:
            with open(self.archivo, "w") as f:
                json.dump(self.scores, f, indent=2)
        except Exception as e:
            print(f"Error guardando high scores: {e}")
    
    def cargar(self):
        """Carga los scores desde un archivo JSON."""
        if not os.path.exists(self.archivo):
            return
        
        try:
            with open(self.archivo, "r") as f:
                datos = json.load(f)
        except Exception as e:
            print(f"Error cargando high scores: {e}")
            self.scores = []
            return
        self.scores = self._sanitizar_scores(datos)
    
    def resetear(self):
        """Resetea todos los scores."""
        self.scores = []
        self.guardar()
