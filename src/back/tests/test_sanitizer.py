from datetime import datetime, timezone

import pytest

from app.errors import DatosInvalidosError
from app.sanitizer.base import RangeSanitizer


def _raw(**trafico):
    base = {"current_speed": 12, "free_flow_speed": 17,
            "current_travel_time": 196, "freeflow_travel_time": 138}
    base.update(trafico)
    return {"vehicle": {"id": "1"}, "clima": {}, "trafico": base,
            "timestamp": datetime.now(timezone.utc)}


def test_velocidad_se_limita_a_90():
    assert RangeSanitizer().sanitize(_raw(current_speed=120))["trafico"]["current_speed"] == 90


def test_velocidad_negativa_lanza_error_422():
    with pytest.raises(DatosInvalidosError) as e:
        RangeSanitizer().sanitize(_raw(current_speed=-5))
    assert e.value.status_code == 422


def test_falta_bloque_requerido():
    raw = _raw()
    raw["vehicle"] = None
    with pytest.raises(DatosInvalidosError):
        RangeSanitizer().sanitize(raw)