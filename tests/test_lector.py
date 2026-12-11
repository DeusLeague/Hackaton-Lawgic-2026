"""Cada oficio de ejemplo detecta exactamente sus requerimientos, su expediente y sus anterioridades."""
from datetime import date
from pathlib import Path

import pytest

from motor.lector import ErrorLectura, leer, texto_de_pdf, validar_texto

EJ = Path(__file__).resolve().parent.parent / "ejemplos"

ESPERADO = {
    "oficio_1_forma.pdf": (["forma_productos_servicios"], "9902281", [], date(2026, 9, 9)),
    "oficio_2_anterioridad.pdf": (["anterioridad_173_xviii"], "9904512",
                                  [("9901234", "MIGADORA"), ("9903377", "MIGA D'ORO")], date(2026, 10, 21)),
    "oficio_3_impedimento_absoluto.pdf": (["impedimento_descriptivo_173_iv"], "9905530", [], date(2026, 11, 17)),
    "oficio_4_mixto.pdf": (["forma_datos_solicitud", "forma_productos_servicios", "anterioridad_173_xviii"],
                           "9906004", [("9908810", "TOÑITA")], date(2026, 12, 9)),
}


@pytest.mark.parametrize("archivo", sorted(ESPERADO))
def test_ejemplo(archivo):
    ids, exp, anteriores, notif = ESPERADO[archivo]
    lec = leer(texto_de_pdf((EJ / archivo).read_bytes()))
    assert sorted(lec.ids) == sorted(ids)
    assert lec.expediente == exp
    assert [(a.numero, a.denominacion) for a in lec.anterioridades] == anteriores
    assert lec.fecha_notificacion == notif
    assert lec.medio_notificacion == "electronica"
    assert lec.titular and "ficticia" not in lec.titular
    assert lec.no_reconocidos == []
    for h in lec.hallazgos:
        assert h.frase_oficio.strip()


def test_ejemplos_llevan_leyenda_en_cada_pagina():
    from pypdf import PdfReader
    for archivo in ESPERADO:
        for p in PdfReader(str(EJ / archivo)).pages:
            assert "DOCUMENTO FICTICIO" in p.extract_text()


def test_texto_pegado_y_no_reconocido():
    texto = ("Expediente: 9900001. Oficio núm.: FIC-0001. Ciudad de México, a 2 de septiembre de 2026. "
             "Se le requiere para que exhiba el certificado de calidad del horno industrial.")
    lec = leer(validar_texto(texto))
    assert lec.ids == []
    assert len(lec.no_reconocidos) == 1


def test_documento_sin_pedidos():
    lec = leer(validar_texto("Se informa la codificación de elementos figurativos de su marca conforme a la "
                             "clasificación de Viena. Expediente 9900002."))
    assert lec.ids == ["resultado_examen_figurativo"]
    assert lec.no_reconocidos == []


def test_limites():
    with pytest.raises(ErrorLectura):
        validar_texto("x" * 70_000)
    with pytest.raises(ErrorLectura):
        texto_de_pdf(b"%PDF-1.4 no es un pdf")
