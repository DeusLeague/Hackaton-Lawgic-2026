"""Verificador y escrito: artículos, citas, fechas, huecos, semáforo y avisos."""
import io
from datetime import date
from pathlib import Path

from docx import Document

from motor import escrito as E
from motor.catalogo import Cita, cargar_catalogo, cargar_escrito_base
from motor.flujo import generar, medio_sugerido, plazo_para, respuestas_automaticas
from motor.lector import leer, texto_de_pdf
from motor.plazos import calcular_surtimiento
from motor.verificador import revisar_articulos, revisar_citas, revisar_fechas

EJ = Path(__file__).resolve().parent.parent / "ejemplos"
HOY = date(2026, 12, 11)


def _caso(archivo, rutas, extra=None, vaciar=None):
    cat = cargar_catalogo()
    lec = leer(texto_de_pdf((EJ / archivo).read_bytes()))
    sel = [E.Seleccion(cat.por_id(i), next(r for r in cat.por_id(i).rutas if r.id == rutas[i])) for i in lec.ids]
    resp = {h.id: h.ejemplo for h in E.huecos_requeridos(sel) if h.ejemplo}
    resp.update(respuestas_automaticas(lec))
    resp.update(extra or {})
    for k in vaciar or []:
        resp.pop(k, None)
    surte = calcular_surtimiento(medio_sugerido(lec), lec.fecha_notificacion)[0]
    plazo = plazo_para([s.req for s in sel], surte, lec.fecha_solicitud)
    color = E.color_de(sel, len(lec.no_reconocidos))
    return generar(lec, sel, resp, plazo, HOY, color), plazo


def _texto_docx(b: bytes) -> str:
    d = Document(io.BytesIO(b))
    partes = [p.text for p in d.paragraphs]
    for s in d.sections:
        partes += [p.text for p in s.header.paragraphs] + [p.text for p in s.footer.paragraphs]
    return "\n".join(partes)


def test_articulos_del_catalogo_y_de_la_guia():
    cat = cargar_catalogo()
    textos = []
    for r in cat.requerimientos:
        textos += [r.nombre_claro, r.nombre_tecnico, r.que_te_piden, r.consecuencia, r.semaforo.regla] + r.documentos
        for ru in r.rutas:
            textos += [ru.explicacion, ru.plantilla, ru.regla_semaforo or ""] + ru.documentos
    assert [x for t in textos for x in revisar_articulos(t)] == []


def test_articulo_inventado_falla():
    assert revisar_articulos("con fundamento en el artículo 999 de la Ley Federal de Protección a la Propiedad Industrial")
    assert revisar_articulos("artículo 173, fracción XXX, de la Ley")
    assert revisar_articulos("artículo 225 sin decir de dónde")
    assert not revisar_articulos("artículo 173, fracción XVIII, de la Ley")


def test_cita_alterada_falla():
    c = cargar_escrito_base().citas()[0]
    mala = Cita(**{**c.model_dump(), "texto": c.texto + " y algo inventado"})
    assert revisar_citas([c]) == []
    assert revisar_citas([mala])


def test_fecha_ajena_falla():
    assert revisar_fechas("vence el 6 de enero de 2027", {date(2027, 1, 6)}) == []
    assert revisar_fechas("vence el 7 de enero de 2027", {date(2027, 1, 6)}) == ["2027-01-07"]


def test_oficio_2_punta_a_punta_amarillo():
    salida, plazo = _caso("oficio_2_anterioridad.pdf", {"anterioridad_173_xviii": "argumentar_no_confusion"})
    assert plazo.vence == date(2027, 1, 6) and plazo.vence_adicional == date(2027, 3, 8)  # caso C2
    assert salida.verificacion.ok, salida.verificacion.motivos()
    assert not salida.faltantes
    assert salida.escrito.color == "amarillo"
    assert salida.escrito.borrador and not salida.listo_para_firmar
    texto = _texto_docx(salida.docx)
    assert E.MARCA_AGUA in texto
    assert "Esto no es asesoría legal" in texto
    assert "PAQUETE PARA TU ABOGADO" in texto
    assert "9901234" in texto and "MIGA D'ORO" in texto
    assert "[[" not in texto
    assert "6 de enero de 2027" in texto


def test_oficio_5_verde_listo_para_firmar():
    # Antes usaba el oficio 1, cuyo plazo venció el 9-nov-2026: la prueba daba por bueno firmar fuera de plazo
    # (hallazgo 1 de la auditoría). El oficio 1 se prueba ahora en test_auditoria.py como caso bloqueado.
    from tests.test_auditoria import caso_verde
    salida = caso_verde()
    assert salida.listo_para_firmar, salida.escrito.motivos_borrador
    texto = _texto_docx(salida.docx)
    assert E.MARCA_AGUA not in texto
    assert "PAQUETE PARA TU ABOGADO" not in texto
    assert "Esto no es asesoría legal" in texto


def test_hueco_vacio_impide_listo():
    salida, _ = _caso("oficio_1_forma.pdf", {"forma_productos_servicios": "precisar_productos"},
                      vaciar=["descripcion_correcta_productos"])
    assert not salida.listo_para_firmar
    assert salida.verificacion.huecos == ["descripcion_correcta_productos"]
    assert E.MARCA_AGUA in _texto_docx(salida.docx)


def test_mixto_manda_el_color_mas_alto():
    salida, _ = _caso("oficio_4_mixto.pdf", {"forma_datos_solicitud": "subsanar_dato",
                                             "forma_productos_servicios": "precisar_productos",
                                             "anterioridad_173_xviii": "suspension_228"})
    assert salida.escrito.color == "rojo"
    assert salida.verificacion.ok, salida.verificacion.motivos()
