"""Pruebas complementarias del motor de plazos (surtimiento y alertas)."""
from datetime import date

from motor.plazos import calcular_plazo, calcular_surtimiento, es_habil


def test_inhabiles_desde_json():
    assert not es_habil(date(2026, 12, 21))  # vacaciones IMPI
    assert not es_habil(date(2027, 1, 5))
    assert es_habil(date(2027, 1, 6))
    assert not es_habil(date(2026, 11, 16))
    assert not es_habil(date(2026, 12, 12))  # sábado


def test_surtimiento_personal_y_consultada_mismo_dia():
    assert calcular_surtimiento("personal", date(2026, 10, 21))[0] == date(2026, 10, 21)
    assert calcular_surtimiento("electronica_consultada", date(2026, 10, 21))[0] == date(2026, 10, 21)


def test_surtimiento_gaceta_habil_siguiente():
    assert calcular_surtimiento("gaceta", date(2026, 11, 13))[0] == date(2026, 11, 17)  # 16-nov inhábil
    assert calcular_surtimiento("gaceta", date(2026, 11, 13), date(2026, 11, 20))[0] == date(2026, 11, 20)


def test_surtimiento_electronica_no_consultada_corte():
    # publicado el 3-nov → corte 15-nov (domingo) → 17-nov hábil (16 inhábil) → surte el 18-nov
    assert calcular_surtimiento("electronica_no_consultada", date(2026, 11, 3))[0] == date(2026, 11, 18)


def test_alerta_anio_sin_acuerdo():
    r = calcular_plazo(date(2027, 11, 10), meses=2)
    assert any("2028" in a for a in r.alertas)
    assert not calcular_plazo(date(2026, 10, 21), meses=2).alertas


def test_alerta_transitorio():
    r = calcular_plazo(date(2026, 10, 21), meses=2, fecha_solicitud=date(2026, 3, 1))
    assert any("4 de abril de 2026" in a for a in r.alertas)
