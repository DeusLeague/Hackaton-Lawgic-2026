"""Las respuestas cerradas deciden el texto del escrito, y el prompt para IA externa no lleva datos personales."""
import itertools
from datetime import date

import pytest

from motor import escrito as E
from motor.catalogo import cargar_catalogo
from motor.flujo import generar, plazo_para
from motor.lector import Anterioridad, Lectura
from motor.prompt_llm import _guias, armar_prompt, campos_llm, leer_respuesta
from motor.revision import Datos

CAT = cargar_catalogo()
RUTAS = [(q.id, r.id) for q in CAT.requerimientos for r in q.rutas]
LEC = Lectura(expediente="9901777", denominacion="MIGADORA", titular="Rosa María Treviño Alcántara",
              anterioridades=[Anterioridad("registro", "9901234", "MIGUITA", "")])


def _caso(rid, ruta, **resp):
    q = CAT.por_id(rid)
    sel = [E.Seleccion(q, next(x for x in q.rutas if x.id == ruta))]
    resp = {"numero_expediente": "9901777", "nombre_promovente": "Rosa María Treviño Alcántara", **resp}
    while faltan := E.huecos_faltantes(sel, resp):
        # Los ejemplos entre paréntesis son instrucciones («(argumentos preparados con asesoría)»): el verificador los
        # detiene si llegan al escrito, así que aquí se sustituyen por un texto cualquiera.
        resp.update({h.id: "Texto de prueba." if h.ejemplo.startswith("(argumentos") or h.ejemplo.startswith("(resumen")
                     else h.ejemplo for h in faltan})
    datos = Datos("electronica_consultada", date(2026, 12, 1), fecha_solicitud=date(2026, 9, 1), lectura_completa=True)
    plazo = plazo_para([q], datos.surtimiento()[0], datos.fecha_solicitud)
    return (generar(LEC, sel, resp, plazo, date(2026, 12, 11), E.color_de(sel), date(2026, 12, 1), date(2026, 9, 1), datos),
            sel, resp)


def _txt(salida):
    return E.texto_plano(salida.escrito)


@pytest.mark.parametrize("rid,ruta", RUTAS)
def test_toda_combinacion_de_opciones_da_un_escrito_verificado(rid, ruta):
    r = next(x for x in CAT.por_id(rid).rutas if x.id == ruta)
    ops = [h for h in r.huecos if h.tipo == "opcion"]
    for combo in itertools.product(*[[o.valor for o in h.opciones] for h in ops]):
        for firma, oferta in (("propio", "productos"), ("rep_moral", "servicios")):
            s, _, _ = _caso(rid, ruta, quien_firma=firma, tipo_oferta=oferta, **{h.id: v for h, v in zip(ops, combo)})
            texto = _txt(s)
            assert s.verificacion.ok, (combo, s.verificacion.motivos())
            assert "{{" not in texto and "[[" not in texto and ".." not in texto
            manif = [b.texto for b in s.escrito.bloques]
            ini, fin = manif.index("M A N I F E S T A C I O N E S"), manif.index("D E R E C H O")
            assert fin - ini >= 3


def test_representante_no_firma_por_propio_derecho():
    s, _, _ = _caso("impedimento_descriptivo_173_iv", "distintividad_adquirida", quien_firma="rep_moral",
                    acredita_representacion="carta_poder")
    assert "por mi propio derecho" not in _txt(s) and "mis intereses" not in _txt(s)
    assert "que la persona solicitante ha efectuado" in _txt(s)
    assert any("Carta poder" in d for d in E.documentos(*_caso("falta_pago", "exhibir_pago", quien_firma="rep_fisica",
                                                              acredita_representacion="carta_poder")[1:]))


def test_empresa_no_comparece_por_propio_derecho():
    s, _, _ = _caso("forma_datos_solicitud", "subsanar_dato", nombre_promovente="Panes Ficticios, S.A. de C.V.")
    assert not s.listo_para_firmar and any("representante" in x for x in s.impide)


def test_limitar_por_representante_pide_poder_de_dominio():
    s, _, _ = _caso("anterioridad_173_xviii", "limitar_productos", quien_firma="rep_moral", acredita_representacion="protesta")
    assert any("actos de dominio" in x for x in s.impide)


def test_sin_pago_no_sale_para_firma():
    assert _caso("forma_datos_solicitud", "subsanar_dato")[0].listo_para_firmar
    assert not _caso("forma_datos_solicitud", "subsanar_dato", pago_contestacion="no")[0].listo_para_firmar


def test_base_del_argumento_cambia_el_texto():
    solo_signos = _txt(_caso("anterioridad_173_xviii", "argumentar_no_confusion", base_argumento="signos")[0])
    assert "Naturaleza y finalidad" not in solo_signos and "no concurre el primero" in solo_signos
    solo_prod = _txt(_caso("anterioridad_173_xviii", "argumentar_no_confusion", base_argumento="productos")[0])
    assert "Aspecto conceptual" not in solo_prod and "no concurre el segundo" in solo_prod


def test_petitorio_de_suspension_y_de_alegatos():
    s = _txt(_caso("anterioridad_173_xviii", "suspension_228")[0])
    assert "Suspender el trámite" in s and "Continuar con el trámite" not in s
    assert "formulados los alegatos" in _txt(_caso("alegatos_229", "formular_alegatos")[0])


def test_prioridad_fuera_de_seis_meses():
    assert any("seis meses" in x for x in _caso("prioridad", "datos_prioridad", fecha_prioridad="5 de enero de 2026")[0].impide)


def test_prompt_completo_y_sin_datos_personales():
    guias = _guias()
    for rid, ruta in RUTAS:
        _, sel, resp = _caso(rid, ruta)
        if not campos_llm(sel[0], resp):
            continue
        assert ruta in guias, ruta
        resp["correo_electronico"], resp["domicilio_notificaciones"] = "rosa@ejemplo.invalid", "Calle Secreta 45"
        h = campos_llm(sel[0], resp)[0]
        resp[h.id] = "Soy Rosa María Treviño Alcántara, vivo en Calle Secreta 45, rosa@ejemplo.invalid, exp. 9901777"
        p = armar_prompt(sel[0], resp, LEC)
        for dato in ("Rosa María", "Calle Secreta", "rosa@ejemplo", "9901777"):
            assert dato not in p, (ruta, dato)
        assert "{{" not in p and "silogismo" in p and sel[0].ruta.fundamento[0].texto in p


def test_ida_y_vuelta_con_la_ia():
    campos, avisos = leer_respuesta("A. Diagnóstico\n```\n[[alegatos]]\nPrimero.\n\nSegundo.\n[[/alegatos]]\n"
                                    "[[correo_electronico]]\nx\n[[/correo_electronico]]\n```", {"alegatos"})
    assert campos == {"alegatos": "Primero.\n\nSegundo."} and len(avisos) == 1
    s, _, _ = _caso("alegatos_229", "formular_alegatos", alegatos="Aplica el artículo 999 de la Ley")
    assert s.verificacion.articulos  # lo que invente la IA lo detiene el verificador
    assert leer_respuesta("nada", {"alegatos"})[1]


def test_por_confirmar_impide_firmar():
    from motor.escrito import avisos
    impide, _ = avisos([], {"diferencias_fonetica": "Suena distinto [POR CONFIRMAR: cómo se pronuncia]."})
    assert any("POR CONFIRMAR" in i for i in impide)
    assert avisos([], {"diferencias_fonetica": "Suena distinto."})[0] == []


@pytest.mark.parametrize("texto", [
    "[[a_b]]\nx y\n[[/a_b]]", "[[a_b]]x y[[/a_b]]", "**[[a_b]]**\nx y\n**[[/a_b]]**",
    "```\n[[ a_b ]]\nx y\n[[ /a_b ]]\n```", "[[a\\_b]]\r\nx y\r\n[[/a\\_b]]"])
def test_lee_la_respuesta_aunque_la_ia_cambie_el_formato(texto):
    assert leer_respuesta(texto, {"a_b"}) == ({"a_b": "x y"}, [])


def test_un_ejemplo_sin_sustituir_no_sale_para_firma():
    s, _, _ = _caso("alegatos_229", "formular_alegatos", alegatos="(resumen de argumentos)")
    assert s.verificacion.relleno and not s.listo_para_firmar


def test_carta_poder_cita_la_fraccion_de_quien_la_otorga():
    for firma, fr in (("rep_fisica", "I"), ("rep_moral", "II")):
        s, _, _ = _caso("alegatos_229", "formular_alegatos", quien_firma=firma, acredita_representacion="carta_poder")
        assert f"en términos del artículo 27, fracción {fr}, de la Ley" in _txt(s)
        assert "por mi propio derecho" not in _txt(s)


def test_no_afirma_que_acompana_lo_que_falta():
    s, _, _ = _caso("anterioridad_173_xviii", "consentimiento", pago_contestacion="no", anexos_listos="no")
    cuerpo = s.escrito.texto("escrito")
    assert "acompaño al presente el comprobante" not in cuerpo and "Tener por exhibido el comprobante" not in cuerpo
    assert E.PENDIENTE_PAGO in cuerpo and E.PENDIENTE_ANEXO in cuerpo
    assert not s.listo_para_firmar and len(s.impide) >= 2
    s, _, _ = _caso("falta_pago", "exhibir_pago", anexos_listos="no")
    assert not s.listo_para_firmar and E.PENDIENTE_ANEXO in s.escrito.texto("escrito")


def test_solo_pregunta_por_anexos_si_los_hay():
    _, sel, resp = _caso("forma_productos_servicios", "precisar_productos")
    assert "anexos_listos" not in resp
    _, sel, resp = _caso("forma_productos_servicios", "precisar_productos", quien_firma="rep_fisica",
                         acredita_representacion="carta_poder")
    assert resp["anexos_listos"] == "si"


def test_el_comprobante_de_pago_se_menciona_una_sola_vez():
    s, _, _ = _caso("forma_productos_servicios", "precisar_productos")
    anexa = next(b.texto for b in s.escrito.bloques if "Anexa: " in b.texto)
    assert anexa.lower().count("comprobante de pago") == 1
    assert "Tener por exhibidos los documentos" not in _txt(s) and "Tener por exhibido el comprobante" in _txt(s)
    s, _, _ = _caso("falta_pago", "exhibir_pago")
    assert "Tener por exhibidos los documentos" in _txt(s)
