"""Arma el escrito de contestación. Estructura fija en código; el texto jurídico sale del catálogo.

Primero se construye un modelo de texto (lista de bloques), que es lo que revisa el verificador.
Después ese mismo modelo se convierte en .docx.
"""
from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Pt, RGBColor

from motor.catalogo import RE_HUECO, EscritoBase, Requerimiento, Ruta, cargar_escrito_base, color_mayor
from motor.lector import Lectura
from motor.plazos import ResultadoPlazo, fecha_corta

AVISO = ("Esto no es asesoría legal. Este documento se generó con una herramienta informativa a partir de "
         "tus respuestas; revísalo antes de firmarlo.")
MARCA_AGUA = "BORRADOR — REVÍSALO CON UN ABOGADO ANTES DE PRESENTAR"
ORDINALES_F = ["PRIMERA", "SEGUNDA", "TERCERA", "CUARTA", "QUINTA", "SEXTA", "SÉPTIMA", "OCTAVA"]
ORDINALES = ["PRIMERO", "SEGUNDO", "TERCERO", "CUARTO", "QUINTO", "SEXTO", "SÉPTIMO", "OCTAVO"]
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_texto(d: date) -> str:
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


@dataclass
class Seleccion:
    req: Requerimiento
    ruta: Ruta


@dataclass
class Bloque:
    tipo: str        # titulo, subtitulo, parrafo, centrado, salto, firma, lista
    texto: str = ""
    seccion: str = "escrito"   # escrito / instrucciones / abogado


@dataclass
class Escrito:
    bloques: list[Bloque] = field(default_factory=list)
    color: str = "verde"
    borrador: bool = False
    motivos_borrador: list[str] = field(default_factory=list)

    def texto(self, seccion: Optional[str] = None) -> str:
        return "\n".join(b.texto for b in self.bloques if seccion is None or b.seccion == seccion)


def rellenar(plantilla: str, respuestas: dict[str, str]) -> str:
    """Sustituye [[hueco]] por su respuesta; deja el hueco visible si falta."""
    def sub(m):
        v = (respuestas.get(m.group(1)) or "").strip()
        return v if v else m.group(0)
    texto = RE_HUECO.sub(sub, plantilla)
    # Contracciones obligatorias cuando la respuesta empieza con "el" ("respecto de el registro" -> "del registro").
    return re.sub(r"\b(de|a) el\b", lambda m: m.group(1) + "l", texto)


def huecos_requeridos(selecciones: list[Seleccion], base: Optional[EscritoBase] = None) -> list:
    base = base or cargar_escrito_base()
    vistos, out = set(), []
    for h in base.huecos() + [h for s in selecciones for h in s.ruta.huecos]:
        if h.id not in vistos:
            vistos.add(h.id)
            out.append(h)
    return out


def huecos_faltantes(selecciones: list[Seleccion], respuestas: dict[str, str]) -> list:
    return [h for h in huecos_requeridos(selecciones) if not (respuestas.get(h.id) or "").strip()]


def color_de(selecciones: list[Seleccion], no_reconocidos: int = 0) -> str:
    colores = [s.req.semaforo.color for s in selecciones] + [s.ruta.semaforo for s in selecciones if s.ruta.semaforo]
    if no_reconocidos:
        colores.append("rojo")
    return color_mayor(colores)


ASUNTOS = {"forma_productos_servicios": "REQUISITOS", "forma_datos_solicitud": "REQUISITOS",
           "falta_pago": "REQUISITOS", "personalidad": "REQUISITOS", "prioridad": "REQUISITOS",
           "anterioridad_173_xviii": "CITA DE ANTERIORIDAD", "impedimento_descriptivo_173_iv": "IMPEDIMENTO LEGAL",
           "impedimento_absoluto_otro": "IMPEDIMENTO LEGAL", "oposicion": "OPOSICIÓN", "alegatos_229": "ALEGATOS"}
PROEMIO = {"REQUISITOS": "diversos requisitos", "CITA DE ANTERIORIDAD": "una cita de anterioridad",
           "IMPEDIMENTO LEGAL": "un impedimento legal", "OPOSICIÓN": "la oposición presentada a mi solicitud",
           "ALEGATOS": "la apertura del periodo de alegatos"}


def _derecho(selecciones: list[Seleccion], con_pago: bool = False) -> str:
    """Párrafo DERECHO armado sólo con los artículos (y fracciones) citados en el catálogo para lo elegido."""
    por_fuente: dict[str, dict[str, list[str]]] = {"LFPPI": {}, "Reg_LFPPI": {}}
    for s in selecciones:
        for c in s.req.fundamento + s.ruta.fundamento:
            if not c.articulo.split()[0].isdigit():
                continue
            fr = por_fuente[c.fuente].setdefault(c.articulo, [])
            if c.fraccion and c.fraccion not in fr:
                fr.append(c.fraccion)
    if con_pago:  # el comprobante de pago que acompaña toda promoción
        fr = por_fuente["Reg_LFPPI"].setdefault("11", [])
        if "VII" not in fr:
            fr.append("VII")
    def lista(arts: dict[str, list[str]]) -> str:
        xs = []
        for a in sorted(arts, key=lambda a: int(a.split()[0])):
            fr = arts[a]
            xs.append(a if not fr else f"{a}, fracción {fr[0]}" if len(fr) == 1
                      else f"{a}, fracciones {', '.join(fr[:-1])} y {fr[-1]}")
        return xs[0] if len(xs) == 1 else "; ".join(xs[:-1]) + " y " + xs[-1]
    nombres = {"LFPPI": "de la Ley Federal de Protección a la Propiedad Industrial",
               "Reg_LFPPI": "del Reglamento de la Ley Federal de Protección a la Propiedad Industrial"}
    partes = [f"{'el artículo' if len(arts) == 1 else 'los artículos'} {lista(arts)} {nombres[f]}"
              for f, arts in por_fuente.items() if arts]
    return "Son aplicables al presente asunto " + ", así como ".join(partes) + "."


def construir(lectura: Lectura, selecciones: list[Seleccion], respuestas: dict[str, str],
              plazo: Optional[ResultadoPlazo], hoy: date, color: str,
              fecha_notificacion: Optional[date] = None, fecha_solicitud: Optional[date] = None) -> Escrito:
    e = Escrito(color=color)
    B = lambda tipo, texto="", seccion="escrito": e.bloques.append(Bloque(tipo, texto, seccion))
    r = respuestas
    denominacion = lectura.denominacion or "la marca solicitada"
    fecha_notificacion = fecha_notificacion or (plazo.surte if plazo else None)
    fecha_solicitud = fecha_solicitud or lectura.fecha_solicitud

    # Rubro
    asuntos = list(dict.fromkeys(ASUNTOS.get(s.req.id, "REQUISITOS") for s in selecciones))
    B("derecha", f"EXPEDIENTE DE MARCA: {rellenar('[[numero_expediente]]', r)}")
    B("derecha", f"SIGNO DISTINTIVO: {denominacion}")
    if lectura.numero_oficio:
        B("derecha", f"OFICIO: {lectura.numero_oficio}")
    B("derecha", "ASUNTO: CONTESTACIÓN A OFICIO DE " + " Y ".join(asuntos) + ".")
    # Destinatario
    for linea in ("H. INSTITUTO MEXICANO DE LA PROPIEDAD INDUSTRIAL", "DIRECCIÓN DIVISIONAL DE MARCAS",
                  "P R E S E N T E."):
        B("negrita", linea)
    # Comparecencia
    B("parrafo", rellenar(
        "[[nombre_promovente]], por mi propio derecho y en mi carácter de solicitante de la marca citada al rubro, "
        "señalando como domicilio para oír y recibir notificaciones el ubicado en [[domicilio_notificaciones]] y "
        "como correo electrónico [[correo_electronico]], ante esta H. Autoridad respetuosamente comparezco y:", r))
    B("titulo", "E X P O N G O")
    oficio = f"oficio {lectura.numero_oficio}" if lectura.numero_oficio else "oficio"
    if lectura.fecha_oficio:
        oficio += f" de fecha {fecha_texto(lectura.fecha_oficio)}"
    notif = (f", el cual manifiesto bajo protesta de decir verdad que me fue notificado el "
             f"{fecha_texto(fecha_notificacion)}") if fecha_notificacion else ""
    temas = [PROEMIO[a] for a in asuntos]
    temas = temas[0] if len(temas) == 1 else ", ".join(temas[:-1]) + " y " + temas[-1]
    B("parrafo", f"Que por medio del presente escrito, dentro del plazo concedido por esa H. Autoridad, vengo a dar "
                 f"contestación al {oficio}{notif}, mediante el cual esa H. Autoridad me comunicó {temas}.")
    # Antecedentes
    B("titulo", "A N T E C E D E N T E S")
    ant = []
    if fecha_solicitud:
        ant.append(f"Con fecha {fecha_texto(fecha_solicitud)} presenté ante ese Instituto la solicitud de registro "
                   f"de la marca {denominacion}, a la que correspondió el expediente citado al rubro.")
    else:
        ant.append(f"Presenté ante ese Instituto la solicitud de registro de la marca {denominacion}, a la que "
                   f"correspondió el expediente citado al rubro.")
    ant.append(f"Mediante el {oficio}, esa H. Autoridad me comunicó lo señalado en el proemio y me concedió plazo "
               f"para manifestar lo que a mi derecho convenga.")
    for i, a in enumerate(ant):
        B("parrafo", f"{ROMANOS[i]}. {a}")
    # Manifestaciones
    B("titulo", "M A N I F E S T A C I O N E S")
    for i, s in enumerate(selecciones):
        B("subtitulo", f"{ORDINALES[i]}. RESPECTO DE: {s.req.nombre_tecnico.upper()}.")
        for parrafo in rellenar(s.ruta.plantilla, r).split("\n\n"):
            B("parrafo", parrafo)
    paga_aparte = any(s.req.id == "falta_pago" for s in selecciones)
    if not paga_aparte:  # toda promoción va pagada (art. 11, fr. VII, del Reglamento)
        B("parrafo", "Asimismo, a efecto de dar cumplimiento integral a lo requerido, y en términos del artículo 11, "
                     "fracción VII, del Reglamento de la Ley Federal de Protección a la Propiedad Industrial, "
                     "acompaño al presente el comprobante de pago de la tarifa correspondiente.")
    # Pruebas
    pruebas = list(dict.fromkeys(rellenar(p, r) for s in selecciones for p in s.ruta.pruebas))
    if pruebas:
        B("titulo", "P R U E B A S")
        for i, p in enumerate(pruebas):
            B("parrafo", f"{ORDINALES_F[i]}. {p}")
    # Derecho
    B("titulo", "D E R E C H O")
    B("parrafo", _derecho(selecciones, con_pago=not paga_aparte))
    # Petitorios
    B("parrafo", "Por lo anteriormente expuesto,")
    B("titulo", "P I D O")
    petitorios = [f"Tener por presentado en tiempo y forma este escrito, desahogando el {oficio}.",
                  "Tener por formuladas las manifestaciones contenidas en el presente escrito y, en su caso, por "
                  "subsanados los requisitos señalados."]
    if pruebas:
        petitorios.append("Tener por ofrecidas y, en su caso, exhibidas las pruebas relacionadas en el presente escrito.")
    if any(s.req.documentos or s.ruta.documentos for s in selecciones):
        petitorios.append("Tener por exhibidos los documentos que se acompañan al presente escrito.")
    if not paga_aparte:
        petitorios.append("Tener por exhibido el comprobante de pago de la tarifa correspondiente al análisis del "
                          "presente escrito.")
    petitorios.append(f"Continuar con el trámite de registro de la marca {denominacion}, en términos del artículo "
                      f"225 de la Ley Federal de Protección a la Propiedad Industrial.")
    for i, p in enumerate(petitorios):
        B("parrafo", f"{ORDINALES[i]}.- {p}")
    B("centrado", "A T E N T A M E N T E")
    B("centrado", rellenar("[[lugar_firma]], a la fecha de su presentación.", r))
    B("firma", rellenar("[[nombre_promovente]]", r))
    return e


def agregar_instrucciones(e: Escrito, selecciones: list[Seleccion], plazo: Optional[ResultadoPlazo],
                          pide_pago: bool = False) -> None:
    S = "instrucciones"
    e.bloques.append(Bloque("salto", "", S))
    e.bloques.append(Bloque("titulo", "CÓMO PRESENTAR ESTE ESCRITO", S))
    pasos = ["Lee todo el escrito. Si algo no es cierto, no lo firmes.",
             "Fírmalo. Si lo presentas en papel, firma a mano en todos los ejemplares. Si lo presentas en línea, "
             "usa una firma electrónica que acepte el IMPI.",
             "Si lo presentas en papel, lleva dos tantos (original y copia)."]
    docs = []
    for s in selecciones:
        docs += s.req.documentos + s.ruta.documentos
    if pide_pago:
        docs.append("el comprobante de pago de la tarifa por contestar el oficio (consulta la vigente en el IMPI y págala antes de presentar)")
    if docs:
        pasos.append("Anexa: " + "; ".join(dict.fromkeys(docs)) + ".")
    if plazo:
        pasos.append(f"Preséntalo a más tardar el {fecha_texto(plazo.vence)}.")
        if any(s.req.plazo and s.req.plazo.admite_adicional for s in selecciones):
            pasos.append(f"Si ya no alcanzas, puedes presentarlo hasta el {fecha_texto(plazo.vence_adicional)} "
                         "pagando el plazo adicional. Consulta la tarifa vigente del IMPI y anexa el comprobante.")
    pasos.append("Consulta en el IMPI la tarifa vigente de cualquier pago que necesites.")
    for i, p in enumerate(pasos, 1):
        e.bloques.append(Bloque("parrafo", f"{i}. {p}", S))


def agregar_paquete_abogado(e: Escrito, lectura: Lectura, selecciones: list[Seleccion],
                            plazo: Optional[ResultadoPlazo], rutas_posibles: dict[str, list[Ruta]]) -> None:
    S = "abogado"
    A = lambda tipo, texto="": e.bloques.append(Bloque(tipo, texto, S))
    A("salto")
    A("titulo", "PAQUETE PARA TU ABOGADO")
    A("parrafo", f"Semáforo: {e.color.upper()}. Expediente {lectura.expediente or 'no identificado'}; "
                 f"marca {lectura.denominacion or 'no identificada'}; oficio {lectura.numero_oficio or 'sin número'}"
                 + (f" de fecha {fecha_texto(lectura.fecha_oficio)}" if lectura.fecha_oficio else "") + ".")
    A("subtitulo", "Requerimientos detectados")
    for s in selecciones:
        fund = "; ".join(c.referencia() for c in s.req.fundamento) or "sin fundamento localizado"
        A("parrafo", f"[{s.req.id}] {s.req.nombre_tecnico}. Fundamento: {fund}. Semáforo: {s.req.semaforo.color} "
                     f"({s.req.semaforo.regla})")
        posibles = ", ".join(x.nombre for x in rutas_posibles.get(s.req.id, []))
        A("parrafo", f"Rutas posibles: {posibles}. Ruta elegida: {s.ruta.nombre}.")
    if plazo:
        A("subtitulo", "Cómputo del plazo")
        for p in plazo.cadena:
            A("parrafo", f"{fecha_corta(p.fecha)} — {p.texto} [{p.fundamento}]")
        for al in plazo.alertas:
            A("parrafo", f"ALERTA: {al}")
    if lectura.anterioridades:
        A("subtitulo", "Anterioridades citadas en el oficio")
        for an in lectura.anterioridades:
            A("parrafo", f"{an.tipo.capitalize()} {an.numero}: {an.denominacion}")


# ---------------------------------------------------------------- .docx

def a_docx(e: Escrito) -> bytes:
    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name = "Arial"
    estilo.font.size = Pt(11)
    sec = doc.sections[0]
    if e.borrador:
        p = sec.header.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(MARCA_AGUA)
        run.bold = True
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
    pie = sec.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rp = pie.add_run(AVISO)
    rp.font.size = Pt(8)
    rp.italic = True

    if e.borrador:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(MARCA_AGUA)
        run.bold = True
        run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
        for m in e.motivos_borrador:
            doc.add_paragraph(f"• {m}").runs[0].font.color.rgb = RGBColor(0xC0, 0x00, 0x00)

    for b in e.bloques:
        if b.tipo == "salto":
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        elif b.tipo == "titulo":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(b.texto).bold = True
        elif b.tipo in ("subtitulo", "negrita"):
            doc.add_paragraph().add_run(b.texto).bold = True
        elif b.tipo == "centrado":
            p = doc.add_paragraph(b.texto)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif b.tipo == "derecha":
            p = doc.add_paragraph(b.texto)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        elif b.tipo == "firma":
            for t in ("", "", "_______________________________", b.texto):
                p = doc.add_paragraph(t)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            p = doc.add_paragraph(b.texto)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def texto_plano(e: Escrito) -> str:
    """Todo lo que va en el .docx, incluidos aviso y marca de agua (para pruebas)."""
    extra = [AVISO] + ([MARCA_AGUA] + e.motivos_borrador if e.borrador else [])
    return "\n".join(extra + [b.texto for b in e.bloques])


def quedan_huecos(texto: str) -> list[str]:
    return sorted(set(RE_HUECO.findall(texto)))
