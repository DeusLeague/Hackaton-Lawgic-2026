"""Cada oficio de ejemplo detecta exactamente sus requerimientos, su expediente y sus anterioridades."""
from datetime import date
from pathlib import Path

import pytest

from motor.lector import MAX_CARACTERES, ErrorLectura, leer, texto_de_pdf, validar_texto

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
        validar_texto("x" * (MAX_CARACTERES + 1))
    with pytest.raises(ErrorLectura):
        texto_de_pdf(b"%PDF-1.4 no es un pdf")


# --- Redacción al estilo real del IMPI (textos inventados, datos ficticios) ---------------------------

ESTILO_REQUISITO = """DIRECCIÓN DIVISIONAL DE MARCAS
Folio que se atiende: 990001.
CIUDAD DE MÉXICO, A 03 DE NOVIEMBRE DE 2026.
Expediente (de marca): 9907001
Asunto: Debe cumplir con el requisito que se indica.
PERSONA FICTICIA EJEMPLO
SIGNO DISTINTIVO: SOL DE MAÍZ y Diseño
En respuesta a su solicitud recibida en este Instituto el 31 DE AGOSTO DE 2026, se le manifiesta que con el objeto
de continuar el trámite respectivo de esta solicitud debe cumplir con los siguientes requisitos:
Con fundamento en lo dispuesto por los artículos 13 y 214 de la Ley Federal de Protección a la Propiedad Industrial; se le requiere:
Indicar en español los términos: GOLDEN CORN; FRESH, toda vez que en la representación del signo se aprecian palabras
en idioma distinto y no fueron indicados en el apartado de Traducción.
Una vez que cumpla con lo requerido, se continuará con el análisis correspondiente.
Ahora bien, de conformidad con lo dispuesto por los artículos 225 y 226 de la Ley Federal de Protección a la Propiedad
Industrial, se le requiere para que dé cumplimiento a lo antes requerido, manifieste lo que a su derecho convenga,
efectúe y exhiba el pago conforme lo establece el artículo 29 de la Tarifa; para lo anterior, se le concede un plazo de
dos meses, apercibido que de no contestar se tendrá por abandonada su solicitud.
DOCUMENTO FICTICIO — NO EMITIDO POR EL IMPI"""


def test_estilo_real_requisito():
    lec = leer(ESTILO_REQUISITO)
    assert lec.ids == ["forma_datos_solicitud"]
    assert lec.no_reconocidos == []
    assert lec.expediente == "9907001"
    assert lec.denominacion == "SOL DE MAÍZ y Diseño"
    assert lec.pide_pago_contestacion


def test_estilo_real_pedido_numerado_fuera_de_catalogo():
    texto = ESTILO_REQUISITO.replace(
        "Indicar en español los términos: GOLDEN CORN; FRESH, toda vez que en la representación del signo se aprecian palabras\nen idioma distinto y no fueron indicados en el apartado de Traducción.",
        "1.- Presentar el convenio de reglas de uso de la marca colectiva, firmado por sus integrantes.")
    lec = leer(texto)
    assert lec.ids == []
    assert len(lec.no_reconocidos) == 1 and "reglas de uso" in lec.no_reconocidos[0]


def test_estilo_real_cita_de_anterioridad():
    texto = ("Asunto: Cita de anterioridad.\nExpediente (de marca): 9907002\nSIGNO DISTINTIVO: PANCITO FELIZ\n"
             "Con relación a la solicitud arriba indicada, se encontró como impedimento legal oponible al registro la "
             "existencia de la siguiente anterioridad:\nEL REGISTRO DE MARCA 9901111 PANCITO, TODA VEZ QUE EL SIGNO "
             "PROPUESTO RESULTA SEMEJANTE EN GRADO DE CONFUSIÓN, CON FUNDAMENTO EN EL ARTÍCULO 173 FRACCIÓN XVIII DE "
             "LA LEY FEDERAL DE PROTECCIÓN A LA PROPIEDAD INDUSTRIAL.\nDOCUMENTO FICTICIO — NO EMITIDO POR EL IMPI")
    lec = leer(texto)
    assert lec.ids == ["anterioridad_173_xviii"]
    assert [(a.tipo, a.numero, a.denominacion) for a in lec.anterioridades] == [("registro", "9901111", "PANCITO")]


def test_escrito_de_oposicion_de_tercero():
    texto = ("EXPEDIENTE DE MARCA No. 9907003 “TACO FELIZ”\nASUNTO: SE PRESENTA OPOSICIÓN\n"
             "PERSONA OPONENTE FICTICIA, personalidad que acredito con la carta poder que se acompaña, con fundamento en "
             "los artículos 221, 222 y 224 de la Ley, manifiesto formal oposición al registro de la solicitud. "
             "Se acompaña el comprobante de pago de la tarifa. Deberá negarse el registro por existir semejanza en "
             "grado de confusión con el registro 9902222 «TAQUITO FELIZ».\nDOCUMENTO FICTICIO — NO EMITIDO POR EL IMPI")
    lec = leer(texto)
    assert lec.es_escrito_oposicion
    assert lec.ids == ["oposicion"] and lec.no_reconocidos == []
