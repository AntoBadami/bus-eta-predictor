from copy import deepcopy
from datetime import datetime
from typing import Protocol

from app.errors import DatosInvalidosError


class Sanitizer(Protocol):
    def sanitize(self, raw: dict) -> dict:
        """
        Recibe y devuelve un dict con:
          vehicle   -> dict del colectivo (MBTA)
          clima     -> dict de Open-Meteo
          trafico   -> dict de tráfico
          timestamp -> datetime en UTC del reporte
        """
        ...


class PassthroughSanitizer:
    """Implementación provisoria: no modifica nada."""

    def sanitize(self, raw: dict) -> dict:
        return raw


# --- Ajustá estos nombres si en tu dict se llaman distinto ---
CLAVES_REQUERIDAS = ("vehicle", "trafico", "timestamp")
CAMPOS_VELOCIDAD = ("current_speed", "free_flow_speed")        # km/h
CAMPOS_TIEMPO = ("current_travel_time", "freeflow_travel_time")  # segundos
VELOCIDAD_MAX_KMH = 90  # mismo criterio que el pipeline de entrenamiento


class RangeSanitizer:
    """Valida estructura y rangos, y corrige lecturas anómalas de velocidad."""

    def sanitize(self, raw: dict) -> dict:
        if not isinstance(raw, dict):
            raise DatosInvalidosError("Los datos recibidos no tienen el formato esperado")

        faltantes = [k for k in CLAVES_REQUERIDAS if raw.get(k) is None]
        if faltantes:
            raise DatosInvalidosError(f"Faltan datos requeridos: {', '.join(faltantes)}")

        if not isinstance(raw["timestamp"], datetime):
            raise DatosInvalidosError("timestamp inválido: se esperaba un datetime")

        data = deepcopy(raw)  # no mutamos la entrada original
        trafico = data["trafico"]
        if not isinstance(trafico, dict):
            raise DatosInvalidosError("El bloque de tráfico es inválido")

        for campo in CAMPOS_VELOCIDAD:
            if campo in trafico:
                v = self._a_numero(trafico[campo], campo)
                if v < 0:
                    raise DatosInvalidosError(f"{campo} no puede ser negativo ({v})")
                trafico[campo] = min(v, VELOCIDAD_MAX_KMH)

        for campo in CAMPOS_TIEMPO:
            if campo in trafico:
                t = self._a_numero(trafico[campo], campo)
                if t < 0:
                    raise DatosInvalidosError(f"{campo} no puede ser negativo ({t})")
                trafico[campo] = t

        return data

    @staticmethod
    def _a_numero(valor, nombre: str) -> float:
        try:
            return float(valor)
        except (TypeError, ValueError):
            raise DatosInvalidosError(f"{nombre} no es numérico: {valor!r}")