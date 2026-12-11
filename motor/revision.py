"""Revisión previa a la firma: lo que impide que el escrito salga «listo para firmar».

El verificador revisa el texto (artículos, citas, fechas, huecos). Aquí se revisa lo que el texto solo no dice:
plazo vencido, fechas incoherentes, régimen jurídico, pedidos sin contestar, productos nuevos y contradicciones entre
el escrito, el oficio y las respuestas. Regla: ante la duda, sale como borrador. Cada bloqueo dice por qué.
"""
from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from docx import Document

from motor import escrito as E
from motor.catalogo import cargar_escrito_base
from motor.lector import Lectura, normalizar
from motor.plazos import ResultadoPlazo, calcular_surtimiento, fecha_larga

# Rutas que declaran que la lista de productos no agrega ni cambia nada (art. 227 de la Ley) → pregunta con la lista.
RUTAS_CON_COTEJO = {"precisar_productos": "descripcion_correcta_productos", "limitar_productos": "productos_que_conservas"}
NUEVO = "No estaba: es un producto nuevo o distinto"


@dataclass
class Datos:
    """Lo que la persona declara en la app, además de las preguntas del escrito."""
    medio: Optional[str] = None
    fecha_medio: Optional[date] = None
    gaceta_indica: Optional[str] = None          # "si" / "no" / "no_se": ¿la Gaceta trae fecha expresa de efectos?
    fecha_gaceta: Optional[date] = None
    fecha_solicitud: Optional[date] = None
    lectura_completa: bool = False               # confirmó que la lista de pedidos coincide con su oficio
    productos_originales: str = ""               # lista de la solicitud, tal como se presentó
    cotejo: dict[str, Optional[str]] = field(default_factory=dict)  # producto nuevo → producto de la solicitud

    def surtimiento(self) -> Optional[tuple[date, str, str]]:
        if not (self.medio and self.fecha_medio):
            return None
        if self.medio == "gaceta" and self.gaceta_indica == "si":
            if not self.fecha_gaceta:
                return None
            return calcular_surtimiento(self.medio, self.fecha_medio, self.fecha_gaceta)
        return calcular_surtimiento(self.medio, self.fecha_medio)


@dataclass
class Bloqueo:
    texto: str
    color: str = "verde"  # color mínimo que impone al semáforo; "verde" = sólo impide firmar


# ------------------------------------------------------------------ fechas y plazo

def incoherencias(lec: Lectura, datos: Datos, hoy: date) -> list[str]:
    """Fechas que no pueden ser ciertas a la vez. Se corrigen en la pantalla."""
    out, notif, sol = [], datos.fecha_medio, datos.fecha_solicitud
    if not notif:
        out.append("Falta la fecha en que te llegó el oficio. Sin ella no se puede calcular tu plazo.")
    if not sol:
        out.append("Falta la fecha en que presentaste tu solicitud. De ella depende qué reglas te aplican.")
    if notif and notif > hoy:
        out.append("La fecha en que te llegó el oficio está en el futuro.")
    if notif and lec.fecha_oficio and notif < lec.fecha_oficio:
        out.append(f"Dices que te llegó el {fecha_larga(notif)}, pero el oficio es del {fecha_larga(lec.fecha_oficio)}: "
                   "no pudo llegarte antes de que lo emitieran.")
    if (notif and lec.fecha_notificacion and notif > lec.fecha_notificacion
            and datos.medio != "electronica_no_consultada"):
        out.append(f"El oficio dice que se notificó el {fecha_larga(lec.fecha_notificacion)} y pusiste una fecha "
                   "posterior. Si la del oficio es la correcta, tu plazo vence antes.")
    if sol and lec.fecha_oficio and sol > lec.fecha_oficio:
        out.append("La fecha de tu solicitud es posterior a la del oficio.")
    elif sol and notif and sol > notif:
        out.append("La fecha de tu solicitud es posterior al día en que te llegó el oficio.")
    if sol and lec.fecha_solicitud and sol != lec.fecha_solicitud:
        out.append(f"El oficio dice que tu solicitud se presentó el {fecha_larga(lec.fecha_solicitud)} y pusiste otra "
                   "fecha.")
    if datos.medio == "gaceta":
        if datos.gaceta_indica == "si" and not datos.fecha_gaceta:
            out.append("Falta la fecha de efectos que indica la Gaceta.")
        elif datos.gaceta_indica not in ("si", "no"):
            out.append("Revisa si la Gaceta indica una fecha en que la notificación surte efectos: de eso depende tu plazo.")
        elif datos.gaceta_indica == "si" and notif and datos.fecha_gaceta < notif:
            out.append("La fecha de efectos que indica la Gaceta es anterior al día en que circuló.")
    if datos.medio == "electronica_no_consultada":
        out.append("Si ya tienes el oficio porque lo abriste en el portal, la notificación cuenta desde ese día y tu "
                   "plazo vence antes. Confirma con un abogado la fecha de corte.")
    s = datos.surtimiento()
    if s and notif and notif <= hoy < s[0]:
        out.append(f"Según tus datos, la notificación surte efectos hasta el {fecha_larga(s[0])}.")
    return out


def vencido(plazo: Optional[ResultadoPlazo], hoy: date) -> bool:
    return plazo is not None and plazo.vence < hoy


def aviso_vencido(plazo: ResultadoPlazo) -> str:
    # Daniel decidió no mostrar el plazo adicional. No se menciona ni se da su fecha, pero tampoco se dice que el
    # derecho se perdió: se manda con un abogado de inmediato.
    return (f"El plazo para contestar venció el {fecha_larga(plazo.vence)}. No presentes este escrito por tu cuenta, pero "
            "tampoco des por perdido tu trámite: lleva hoy mismo tu oficio con un abogado para que revise si todavía "
            "puedes contestar.")


# ------------------------------------------------------------------ productos

def lista_productos(texto: str) -> list[str]:
    return list(dict.fromkeys(x.strip(" .") for x in re.split(r"[;\n]", texto or "") if x.strip(" .")))


def producto_en(producto: str, originales: list[str]) -> Optional[str]:
    """El producto de la solicitud que coincide literalmente (sin acentos ni mayúsculas), si lo hay."""
    n = normalizar(producto)
    return next((o for o in originales if normalizar(o) == n), None)


def revisar_productos(sel: list[E.Seleccion], respuestas: dict[str, str], datos: Datos) -> list[Bloqueo]:
    out = []
    for s in sel:
        hueco = RUTAS_CON_COTEJO.get(s.ruta.id)
        if not hueco:
            continue
        originales = lista_productos(datos.productos_originales)
        nuevos = lista_productos(respuestas.get(hueco, ""))
        if not originales:
            out.append(Bloqueo("Falta la lista de productos de tu solicitud original. Sin compararla, el escrito no puede "
                               "declarar que no agregas ni cambias productos."))
            continue
        agregados = [p for p in nuevos if datos.cotejo.get(p) == NUEVO]
        sin = [p for p in nuevos if p not in agregados and not producto_en(p, originales)
               and datos.cotejo.get(p) not in originales]
        if agregados:
            out.append(Bloqueo("Agregas o cambias productos (" + "; ".join(agregados) + "). El IMPI lo trata como un "
                               "trámite nuevo y puedes perder la fecha de tu solicitud. Quítalos o consulta a un abogado.",
                               "amarillo"))
        if sin:
            out.append(Bloqueo("Falta decir de qué producto de tu solicitud viene cada uno de estos: " + "; ".join(sin) + "."))
    return out


# ------------------------------------------------------------------ contradicciones del escrito

def contradicciones(e: E.Escrito, lec: Lectura, sel: list[E.Seleccion], respuestas: dict[str, str],
                    plazo: Optional[ResultadoPlazo], hoy: date) -> list[Bloqueo]:
    out, cuerpo = [], normalizar(e.texto("escrito"))
    exp = re.sub(r"\D", "", respuestas.get("numero_expediente", ""))
    if lec.expediente and exp and exp != lec.expediente:
        out.append(Bloqueo(f"El expediente que escribiste ({exp}) no es el del oficio ({lec.expediente})."))
    nombre = normalizar(respuestas.get("nombre_promovente", ""))
    if lec.titular and nombre and normalizar(lec.titular) != nombre:
        out.append(Bloqueo(f"El solicitante que escribiste no coincide con el titular del oficio ({lec.titular})."))
    if vencido(plazo, hoy) and re.search(r"dentro del plazo|en tiempo y forma", cuerpo):
        out.append(Bloqueo("El escrito afirma que se presenta a tiempo, pero el plazo ya venció.", "rojo"))
    # Una empresa no comparece por propio derecho: lo hace su representante.
    if "por mi propio derecho" in cuerpo and re.search(
            r"\bs\.? ?a\.?(?: p\.? ?i\.?)?(?: b\.?)?\b(?: de c\.? ?v\.?)?|\bs\.? de r\.? ?l\b|\bs\.? ?a\.? ?s\b|"
            r"\bs\.? ?c\.?$|\ba\.? ?c\.?$|sociedad|asociacion civil|cooperativa", nombre):
        out.append(Bloqueo("El solicitante parece una empresa y el escrito dice «por mi propio derecho». Una empresa "
                           "contesta por medio de su representante, que debe acreditar sus facultades.", "amarillo"))
    atendidos = {s.req.id for s in sel}
    faltan = [h.id for h in lec.hallazgos if h.id not in atendidos and h.id not in NO_PIDEN_RESPUESTA]
    if faltan:
        out.append(Bloqueo("El escrito no contesta todo lo que pide el oficio: " + ", ".join(faltan) + ".", "rojo"))
    return out


NO_PIDEN_RESPUESTA = {"aviso_suspension_228", "resultado_examen_figurativo"}


# ------------------------------------------------------------------ todo junto

def ajustar_por_vencimiento(e: E.Escrito, plazo: Optional[ResultadoPlazo], hoy: date) -> None:
    """Con el plazo vencido, el escrito no afirma que se presenta a tiempo ni da la fecha vencida como límite."""
    if not vencido(plazo, hoy):
        return
    for b in e.bloques:
        b.texto = b.texto.replace("dentro del plazo concedido por esa H. Autoridad, ", "").replace(" en tiempo y forma", "")
        if b.seccion == "instrucciones":
            b.texto = re.sub(r"Preséntalo a más tardar el .*", aviso_vencido(plazo), b.texto)


def quitar_afirmaciones_sin_respaldo(e: E.Escrito, sel: list[E.Seleccion], respuestas: dict[str, str],
                                     datos: Datos) -> None:
    """Lo que la persona no ha confirmado no se afirma, ni siquiera en el borrador: queda marcado como pendiente."""
    sin_cotejo = bool(revisar_productos(sel, respuestas, datos))
    pregunta_pago = any(h.id == "pago_contestacion" for h in cargar_escrito_base().huecos())
    sin_pago = pregunta_pago and respuestas.get("pago_contestacion") != "si"
    for b in e.bloques:
        if b.seccion != "escrito":
            continue
        if sin_cotejo:
            b.texto = re.sub(r"(?:Manifiesto que esta precisión|Esta (?:precisión|limitación)) no aumenta [^.]*\.",
                             "[PENDIENTE: comparar esta lista con la de la solicitud antes de declarar que no se agregan ni "
                             "cambian productos o servicios.]", b.texto)
        if sin_pago and re.search(r"acompaño al presente el comprobante de pago|Tener por exhibido el comprobante de pago",
                                  b.texto):
            b.texto = "[PENDIENTE: pagar la tarifa y anexar el comprobante antes de declarar que se acompaña.]"


def bloqueos(lec: Lectura, sel: list[E.Seleccion], respuestas: dict[str, str], plazo: Optional[ResultadoPlazo],
             hoy: date, datos: Datos, e: E.Escrito) -> list[Bloqueo]:
    out = []
    if lec.fuera_de_alcance:
        out.append(Bloqueo(f"El documento parece {lec.fuera_de_alcance}: esta app no lo contesta.", "rojo"))
    if lec.origen_dudoso:
        out.append(Bloqueo("Nada en el documento indica que lo haya emitido el IMPI.", "amarillo"))
    out += [Bloqueo(f"Pedido del oficio que esta app no sabe contestar: «{x}»", "rojo") for x in lec.no_reconocidos]
    if lec.paginas_sin_texto:
        out.append(Bloqueo("No pudimos leer el texto de la página " + ", ".join(map(str, lec.paginas_sin_texto)) +
                           " de tu PDF. Ahí puede haber otro pedido: revísala y pega su texto."))
    if not datos.lectura_completa:
        out.append(Bloqueo("Falta que confirmes que lo que leímos es todo lo que te piden. Si contestas sólo una parte, "
                           "puedes perder el trámite."))
    if vencido(plazo, hoy):
        out.append(Bloqueo(aviso_vencido(plazo), "rojo"))
    out += [Bloqueo(x) for x in incoherencias(lec, datos, hoy)]
    if plazo is None:
        out.append(Bloqueo("No se pudo calcular el plazo para contestar."))
    else:
        out += [Bloqueo(a, "amarillo") for a in plazo.alertas]
    return out + revisar_productos(sel, respuestas, datos) + contradicciones(e, lec, sel, respuestas, plazo, hoy)


def docx_fiel(docx: bytes, e: E.Escrito) -> bool:
    """El archivo que se descarga (no sólo el modelo) trae todo el escrito, en orden, y ningún hueco."""
    texto = "\n".join(p.text for p in Document(io.BytesIO(docx)).paragraphs)
    i = 0
    for b in e.bloques:
        if b.texto:
            i = texto.find(b.texto, i)
            if i == -1:
                return False
    return not E.quedan_huecos(texto)
