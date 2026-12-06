import zipfile

import pytest

from app.geo.traza import ProcesadorTraza

SHAPE = "TEST01"
LON = -71.0

# Traza recta N-S de 0.02° de latitud (~2.22 km), con 3 puntos
SHAPES_TXT = (
    "shape_id,shape_pt_lat,shape_pt_lon,shape_pt_sequence\n"
    f"{SHAPE},42.01,{LON},2\n"
    f"{SHAPE},42.00,{LON},1\n"
    f"{SHAPE},42.02,{LON},3\n"
)


@pytest.fixture
def traza(tmp_path):
    zip_path = tmp_path / "gtfs_mini.zip"
    with zipfile.ZipFile(zip_path, "w") as z:
        z.writestr("shapes.txt", SHAPES_TXT)
    return ProcesadorTraza(zip_path, {SHAPE})


def test_largo_total_coherente(traza):
    # 0.02° de latitud ≈ 2.22 km
    assert traza._largos_km[SHAPE] == pytest.approx(2.224, rel=0.01)


def test_distancia_en_inicio_medio_y_final(traza):
    total = traza._largos_km[SHAPE]
    assert traza.distancia_en_traza(SHAPE, LON, 42.00) == pytest.approx(0.0, abs=0.001)
    assert traza.distancia_en_traza(SHAPE, LON, 42.01) == pytest.approx(total / 2, rel=0.01)
    assert traza.distancia_en_traza(SHAPE, LON, 42.02) == pytest.approx(total, rel=0.001)


def test_distancia_siempre_entre_0_y_largo_total(traza):
    total = traza._largos_km[SHAPE]
    # puntos antes del inicio, sobre la traza, después del final y al costado
    for lat, lon in [(41.90, LON), (42.005, LON), (42.015, LON + 0.001), (42.50, LON)]:
        d = traza.distancia_en_traza(SHAPE, lon, lat)
        assert 0 <= d <= total


def test_desvio_cero_sobre_la_traza(traza):
    assert traza.distancia_fuera_de_traza(SHAPE, LON, 42.005) == pytest.approx(0.0, abs=1.0)


def test_desvio_aproximado_de_100_metros(traza):
    # 0.0012° de longitud a esta latitud ≈ 100 m
    d = traza.distancia_fuera_de_traza(SHAPE, LON + 0.0012, 42.005)
    assert d == pytest.approx(100, rel=0.05)


def test_shape_inexistente_lanza_error(tmp_path):
    zip_path = tmp_path / "gtfs_mini.zip"
    with zipfile.ZipFile(zip_path, "w") as z:
        z.writestr("shapes.txt", SHAPES_TXT)
    with pytest.raises(ValueError):
        ProcesadorTraza(zip_path, {"NO_EXISTE"})