"""Regla dura: cada cita textual del catálogo existe literal en fuentes/*.txt y en la página citada.

La comparación sólo normaliza espacios y saltos de línea (y quita encabezados de página).
"""
from pathlib import Path

import pytest

from motor.catalogo import EscritoBase, Catalogo
from motor.fuentes import cargar

CAT = Path(__file__).resolve().parent.parent / "catalogo"


def _citas():
    eb = EscritoBase.model_validate_json((CAT / "escrito_base.json").read_text(encoding="utf-8"))
    citas = [("escrito_base", c) for c in eb.citas()]
    ruta = CAT / "requerimientos.json"
    if ruta.exists():
        cat = Catalogo.model_validate_json(ruta.read_text(encoding="utf-8"))
        for r in cat.requerimientos:
            citas += [(r.id, c) for c in r.citas()]
        citas += [("fuera_de_alcance", c) for f in cat.fuera_de_alcance for c in f.fundamento]
        citas += [(f"general:{k}", c) for k, v in cat.fundamentos_generales.items() for c in v]
    return citas


CITAS = _citas()


@pytest.mark.parametrize("origen,cita", CITAS,
                         ids=[f"{o}:{c.fuente}:{c.articulo}:{i}" for i, (o, c) in enumerate(CITAS)])
def test_cita_literal_en_su_pagina(origen, cita):
    paginas = cargar(cita.fuente).buscar(cita.texto)
    assert paginas, f"[{origen}] cita no encontrada literal en {cita.fuente}: {cita.texto[:80]}…"
    assert cita.pagina in paginas, f"[{origen}] la cita está en pág. {paginas}, no en {cita.pagina}"


def test_cita_inexistente_falla():
    assert cargar("Reg_LFPPI").buscar("Este texto no existe en el Reglamento de ninguna forma") == []
