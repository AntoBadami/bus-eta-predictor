from datetime import datetime, timezone

from app.features import COLUMNAS, construir_features

VEHICULO = {"direction_id": 0, "current_status": "IN_TRANSIT_TO", "occupancy_status": "FULL"}
CLIMA = {"temperature_2m": 4.1, "precipitation": 0.0, "relative_humidity_2m": 81,
         "weather_code": 3, "is_day": 0}
TRAFICO = {"current_speed": 12.0, "free_flow_speed": 17.0,
           "current_travel_time": 196.0, "freeflow_travel_time": 138.0}
TS = datetime(2026, 12, 4, 15, 0, tzinfo=timezone.utc)


def _construir():
    return construir_features(VEHICULO, CLIMA, TRAFICO, TS, 2.971, 0.585)


def test_columnas_y_orden_del_modelo():
    X = _construir()
    assert list(X.columns) == COLUMNAS
    assert X.shape == (1, 16)


def test_clima_y_velocidad_traza_no_llegan_al_modelo():
    X = _construir()
    for col in ("temperature_2m", "precipitation", "relative_humidity_2m",
                "weather_code", "is_day_encoded", "velocidad_traza_kmh"):
        assert col not in X.columns


def test_valores_derivados():
    X = _construir()
    assert X["eta_teorico_actual"].iloc[0] == 0.585 / 12.0 * 3600
    assert X["ratio_velocidad"].iloc[0] == 12.0 / 17.0
    assert X["occupancy_encoded"].iloc[0] == 3