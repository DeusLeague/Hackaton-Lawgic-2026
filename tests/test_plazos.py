"""Casos de cómputo de plazos verificados por Daniel. NO modificar un caso para que pase."""
from datetime import date

import pytest

from motor.plazos import calcular_plazo

# (caso, surte efectos, inicial A, inicial B, adicional A, adicional B) con N = 2 meses
CASOS = [
    ("C1", date(2026, 9, 9), date(2026, 11, 10), date(2026, 11, 9), date(2027, 1, 11), date(2027, 1, 11)),
    ("C2", date(2026, 10, 21), date(2027, 1, 6), date(2027, 1, 6), date(2027, 3, 8), date(2027, 3, 8)),
    ("C3", date(2026, 7, 30), date(2026, 10, 1), date(2026, 9, 30), date(2026, 12, 2), date(2026, 11, 30)),
    ("C4", date(2026, 9, 14), date(2026, 11, 17), date(2026, 11, 17), date(2027, 1, 18), date(2027, 1, 18)),
    ("C5", date(2026, 10, 30), date(2027, 1, 6), date(2027, 1, 6), date(2027, 3, 8), date(2027, 3, 8)),
    ("C6", date(2026, 11, 17), date(2027, 1, 18), date(2027, 1, 18), date(2027, 3, 19), date(2027, 3, 18)),
    ("C7", date(2026, 12, 9), date(2027, 2, 10), date(2027, 2, 9), date(2027, 4, 12), date(2027, 4, 9)),
    ("C8", date(2026, 8, 14), date(2026, 10, 19), date(2026, 10, 14), date(2027, 1, 6), date(2026, 12, 14)),
]


@pytest.mark.parametrize("caso,surte,ini_a,ini_b,adic_a,adic_b", CASOS, ids=[c[0] for c in CASOS])
def test_casos_verificados(caso, surte, ini_a, ini_b, adic_a, adic_b):
    r = calcular_plazo(surte, meses=2)
    assert r.inicial_a == ini_a
    assert r.inicial_b == ini_b
    assert r.adicional_a == adic_a
    assert r.adicional_b == adic_b
    assert r.vence == min(ini_a, ini_b)
    assert r.vence_adicional == min(adic_a, adic_b)
