"""Regresión de los diez hallazgos prioritarios de la auditoría (docs/correcciones_auditoria.md).

Cada prueba reproduce el escenario en que la app entregaba algo firmable (o perdía un pedido) y exige que ya no pase.
"""
import io
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

import pytest
from docx import Document

from motor import escrito as E
from motor.catalogo import cargar_catalogo
from motor.flujo import generar, plazo_para, respuestas_automaticas
from motor.lector import leer, texto_de_pdf
from motor.plazos import calcular_plazo, es_habil, habil_siguiente, inicio_reglamento
from motor.revision import NUEVO, Datos, incoherencias
from motor.verificador import revisar_articulos, revisar_fechas

EJ = Path(__file__).resolve().parent.parent / "ejemplos"
HOY = date(2026, 12, 11)
ORIGINAL = "productos de panadería y demás artículos relacionados"
DATOS = Datos("electronica_consultada", date(2026, 11, 24), fecha_solicitud=date(2026, 8, 3), lectura_completa=True,
              productos_originales=ORIGINAL)
IMPI = ("Instituto Mexicano de la Propiedad Industrial. Expediente: 9900001. Ciudad de México, a 12 de noviembre de 2026. ")


def correr(lec, datos, hoy=HOY, rutas=None, **cambios):
    cat = cargar_catalogo()
    sel = [E.Seleccion(cat.por_id(i), next((r for r in cat.por_id(i).rutas if r.id == (rutas or {}).get(i)),
                                           cat.por_id(i).rutas[0])) for i in lec.ids if cat.por_id(i).pide_respuesta]
    resp = {h.id: h.ejemplo for h in E.huecos_requeridos(sel) if h.ejemplo}
    resp.update({k: v for k, v in respuestas_automaticas(lec).items()} | cambios)
    if not datos.cotejo and "descripcion_correcta_productos" in resp:
        datos = replace(datos, cotejo={x.strip(): ORIGINAL for x in resp["descripcion_correcta_productos"].split(";")})
    s = datos.surtimiento()
    plazo = plazo_para([x.req for x in sel], s[0], datos.fecha_solicitud) if s else None
    return generar(lec, sel, resp, plazo, hoy, E.color_de(sel, len(lec.no_reconocidos)), datos.fecha_medio,
                   datos.fecha_solicitud, datos)


def ejemplo(nombre):
    return leer(texto_de_pdf((EJ / nombre).read_bytes()))


def caso_verde(datos=DATOS, hoy=HOY, **cambios):
    return correr(ejemplo("oficio_5_forma_vigente.pdf"), datos, hoy, **cambios)


def texto_docx(salida):
    return "\n".join(p.text for p in Document(io.BytesIO(salida.docx)).paragraphs)


def test_caso_verde_sigue_saliendo():
    s = caso_verde()
    assert s.listo_para_firmar, s.escrito.motivos_borrador
    assert E.MARCA_AGUA not in texto_docx(s)


# ---- 1. Plazo vencido
def test_01_plazo_vencido_no_se_firma():
    d = replace(DATOS, fecha_medio=date(2026, 9, 9), fecha_solicitud=date(2026, 5, 12))
    s = correr(ejemplo("oficio_1_forma.pdf"), d)
    t = texto_docx(s)
    assert not s.listo_para_firmar and s.color == "rojo" and E.MARCA_AGUA in t
    assert "dentro del plazo concedido" not in t and "en tiempo y forma" not in t and "a más tardar" not in t
    assert "tampoco des por perdido" in t
    assert "226" not in t and "adicional" not in t.lower()  # decisión de Daniel: no se muestra el plazo adicional


def test_01_el_ultimo_dia_si_y_el_siguiente_no():
    vence = calcular_plazo(date(2026, 11, 24), 2).vence
    assert caso_verde(hoy=vence).listo_para_firmar
    assert not caso_verde(hoy=vence + timedelta(days=1)).listo_para_firmar


# ---- 2. Una frase reconocida no oculta otra obligación
@pytest.mark.parametrize("texto,oculto", [
    ("La lista resulta imprecisa; deberá precisar los productos conforme a la Lista Alfabética y exhibir el convenio "
     "de cotitularidad.", "cotitularidad"),
    ("Los productos son imprecisos. Deberá precisar los productos. Asimismo, deberá presentar el convenio firmado por "
     "las personas cotitulares.", "cotitulares"),
    ("Precise los productos conforme a la Lista Alfabética. Asimismo, deberá exhibir el plano del local.", "plano"),
    ("Con fundamento en el artículo 217, se le requiere para que exhiba el convenio de uso.", "convenio"),
    ("Se le concede un plazo de dos meses para que exhiba el dictamen sanitario.", "dictamen"),
    ("No se acompañó el convenio de cotitularidad a que se refiere la Ley.", "cotitularidad"),
    ("Se le requiere el estado de cuenta del solicitante.", "estado de cuenta"),
    ("Se le requiere: 1) Precisar los productos conforme a la Lista Alfabética y presentar el plano del local. "
     "2) Indicar la traducción del signo. Una vez que cumpla con lo requerido se continuará.", "plano"),
])
def test_02_obligacion_independiente(texto, oculto):
    lec = leer(IMPI + texto)
    assert any(oculto in x for x in lec.no_reconocidos), (lec.ids, lec.pedidos, lec.no_reconocidos)
    if lec.ids:
        s = correr(lec, DATOS)
        assert not s.listo_para_firmar and s.color == "rojo"


def test_02_pedidos_anaforicos_y_de_tramite_no_son_falsa_alarma():
    lec = leer(IMPI + "Omitió señalar la ubicación del establecimiento. Deberá subsanar dicha omisión. Se le concede un "
               "plazo de dos meses para que manifieste lo que a su derecho convenga, efectúe y exhiba el pago de la tarifa.")
    assert lec.ids == ["forma_datos_solicitud"] and lec.no_reconocidos == []


def test_02_sin_confirmar_la_lista_no_se_firma():
    assert not caso_verde(replace(DATOS, lectura_completa=False)).listo_para_firmar


# ---- 3. Fechas
@pytest.mark.parametrize("cambio", [
    {"fecha_medio": None}, {"fecha_solicitud": None},
    {"fecha_medio": date(2026, 12, 20)},                                             # futura
    {"fecha_medio": date(2026, 11, 2)},                                              # anterior al oficio (12-nov)
    {"fecha_medio": date(2026, 12, 4)},                                              # posterior a la del oficio
    {"fecha_solicitud": date(2026, 11, 20)}, {"fecha_solicitud": date(2026, 8, 10)},  # no es la del oficio
])
def test_03_fechas_faltantes_o_incoherentes(cambio):
    d = replace(DATOS, **cambio)
    assert incoherencias(ejemplo("oficio_5_forma_vigente.pdf"), d, HOY)
    assert not caso_verde(d).listo_para_firmar


def test_03_sin_datos_confirmados_nunca_esta_listo():
    cat, lec = cargar_catalogo(), ejemplo("oficio_5_forma_vigente.pdf")
    r = cat.por_id("forma_productos_servicios")
    sel = [E.Seleccion(r, r.rutas[0])]
    resp = {h.id: h.ejemplo for h in E.huecos_requeridos(sel)} | respuestas_automaticas(lec)
    plazo = plazo_para([r], date(2026, 11, 24), date(2026, 8, 3))
    assert not generar(lec, sel, resp, plazo, HOY, "verde").listo_para_firmar


# ---- 4. Gaceta
def test_04_fecha_expresa_de_la_gaceta():
    d = Datos("gaceta", date(2026, 11, 24), "si", date(2026, 12, 1), date(2026, 8, 3), True)
    assert d.surtimiento()[0] == date(2026, 12, 1)
    assert replace(d, gaceta_indica="no").surtimiento()[0] == date(2026, 11, 25)
    assert replace(d, fecha_gaceta=None).surtimiento() is None
    lec = ejemplo("oficio_5_forma_vigente.pdf")
    assert not incoherencias(lec, d, HOY)
    assert incoherencias(lec, replace(d, gaceta_indica="no_se"), HOY)
    assert incoherencias(lec, replace(d, fecha_gaceta=date(2026, 11, 20)), HOY)  # antes de que circulara


# ---- 5. Régimen transitorio y calendario
def test_05_entrada_en_vigor_del_reglamento():
    # Conteo independiente: 60 días hábiles después del 28-abr-2026.
    d, n = date(2026, 4, 28), 0
    while n < 60:
        d += timedelta(days=1)
        n += es_habil(d)
    assert inicio_reglamento() == d == date(2026, 7, 23)


def test_05_solicitud_anterior_al_reglamento_sale_en_borrador():
    lec = ejemplo("oficio_5_forma_vigente.pdf")
    lec.fecha_solicitud = date(2026, 7, 22)
    s = correr(lec, replace(DATOS, fecha_solicitud=date(2026, 7, 22)))
    assert not s.listo_para_firmar and s.color == "amarillo"
    assert "Reglamento de 2026" in texto_docx(s)
    assert s.verificacion.ok, s.verificacion.motivos()


def test_05_anio_sin_calendario_bloquea():
    lec = ejemplo("oficio_5_forma_vigente.pdf")
    lec.fecha_notificacion = lec.fecha_oficio = date(2027, 11, 10)
    s = correr(lec, replace(DATOS, fecha_medio=date(2027, 11, 10)), hoy=date(2027, 11, 20))
    assert not s.listo_para_firmar and s.color == "amarillo"


# ---- 8. Productos
def test_08_producto_nuevo_o_sin_cotejar():
    base = {"pan": ORIGINAL, "pasteles": ORIGINAL}
    ok = caso_verde(replace(DATOS, cotejo=base), descripcion_correcta_productos="pan; pasteles")
    assert ok.listo_para_firmar, ok.escrito.motivos_borrador
    nuevo = caso_verde(replace(DATOS, cotejo=base | {"café": NUEVO}), descripcion_correcta_productos="pan; pasteles; café")
    assert not nuevo.listo_para_firmar and nuevo.color == "amarillo"
    assert not caso_verde(replace(DATOS, cotejo=base), descripcion_correcta_productos="pan; pasteles; café").listo_para_firmar
    assert not caso_verde(replace(DATOS, cotejo=base, productos_originales="")).listo_para_firmar


def test_08_sin_cotejo_el_escrito_no_afirma_que_no_hubo_sustitucion():
    s = caso_verde(replace(DATOS, productos_originales=""))
    assert "no aumenta el número de productos ni sustituye" not in texto_docx(s)


# ---- 9. Documentos que no son un requerimiento
@pytest.mark.parametrize("texto", [
    "Asunto: Negativa. Se niega el registro por la anterioridad citada, artículo 173, fracción XVIII.",
    "Asunto: Requisitos de la solicitud de renovación. Deberá exhibir carta poder.",
    "Asunto: Título de registro de marca. Productos específicos de la clase 30.",
])
def test_09_fuera_de_alcance(texto):
    lec = leer(IMPI + texto)
    assert lec.fuera_de_alcance
    if lec.ids:
        assert not correr(lec, DATOS).listo_para_firmar


def test_09_documento_ajeno_al_impi():
    assert leer("Su factura describe productos específicos de forma imprecisa. Deberá pagar el adeudo el viernes.").origen_dudoso


def test_09_cita_de_oposicion_no_borra_hallazgos():
    lec = leer(IMPI + "Se le comunica que un tercero presentó escrito en el que señala: manifiesto formal oposición. "
               "Asimismo, deberá indicar la traducción del signo y exhibir el convenio de cotitularidad.")
    assert {"oposicion", "forma_datos_solicitud"} <= set(lec.ids)
    assert not lec.es_escrito_oposicion and lec.no_reconocidos


# ---- 10. Verificador
def test_10_articulo_existente_pero_inaplicable():
    s = caso_verde(descripcion_correcta_productos="pan conforme al artículo 228 de la Ley")
    assert any("no corresponde" in x for x in s.verificacion.articulos) and not s.listo_para_firmar


def test_10_fracciones_multiples_y_otros_formatos():
    assert revisar_articulos("artículo 173, fracciones XVIII y XXX, de la Ley")
    assert revisar_articulos("fracción XXX del artículo 173 de la Ley")
    assert revisar_articulos("numeral 999 de la Ley")
    assert not revisar_articulos("artículo 173, fracciones IV y XVIII, de la Ley")


@pytest.mark.parametrize("texto", ["31/02/2026", "45-13-2026", "2026-02-30", "31.04.2026", "31 de febrero de 2026"])
def test_10_fechas_imposibles(texto):
    assert revisar_fechas(f"el {texto}", set()) == ["una fecha que no existe en el calendario"]


def test_10_fecha_numerica_ajena():
    assert revisar_fechas("vence 07/01/2027", {date(2027, 1, 6)}) == ["2027-01-07"]
    assert revisar_fechas("vence 06/01/2027", {date(2027, 1, 6)}) == []


@pytest.mark.parametrize("cambio", [
    {"numero_expediente": "1234567"}, {"nombre_promovente": "Otra Persona Ficticia"},
    {"domicilio_notificaciones": "por definir"}, {"domicilio_notificaciones": "________"},
])
def test_10_contradicciones_y_relleno(cambio):
    assert not caso_verde(**cambio).listo_para_firmar
