"""Lectura determinista del oficio: frases del catálogo + expresiones regulares. Sin IA.

El documento se procesa en memoria; nunca se escribe en disco.
"""
from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from pypdf import PdfReader

from motor.catalogo import Catalogo, cargar_catalogo

MAX_BYTES_PDF = 5 * 1024 * 1024
MAX_CARACTERES = 200_000  # un escrito de oposición de 40 págs. ronda 90,000
MIN_CARACTERES_PDF = 200   # menos que esto: probablemente escaneado

MESES = {m: i for i, m in enumerate(
    ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
     "septiembre", "octubre", "noviembre", "diciembre"], start=1)}

# Señales de que un párrafo pide algo a la persona. Si un párrafo con estas señales no
# coincide con ningún requerimiento del catálogo ni con una frase de trámite, se reporta
# como "requerimiento no reconocido".
SENALES = [r"se le requiere", r"deber[aá] (usted )?(presentar|exhibir|subsanar|aclarar|manifestar|acreditar|indicar|corregir|limitar|precisar|exhibir)",
           r"se le (concede|otorga) un plazo", r"manifieste lo que a su derecho convenga", r"\bsubsane\b",
           r"se le solicita", r"debera dar cumplimiento", r"se le previene"]
# Párrafos de trámite comunes a casi todo oficio (plazo, apercibimiento, firma): no son requerimientos.
TRAMITE = [r"plazo de dos meses", r"plazo adicional", r"se tendra por abandonada", r"apercib",
           r"en terminos del articulo 226", r"con fundamento en", r"atentamente", r"sufragio",
           r"documento ficticio", r"articulos 225 y 226", r"efectue y exhiba el pago", r"tarifa por los servicios",
           r"una vez que cumpla con lo requerido"]
# Los oficios de requisitos suelen listar los pedidos en infinitivo después de "se le requiere:"
# ("Indicar…", "Aclarar…", "Presentar…"). Cada oración de ese bloque cuenta como pedido.
FIN_BLOQUE = r"una vez que cumpla|ahora bien|se firma con fundamento|atentamente"
# Escrito de oposición de un tercero (lo que hay que contestar). Su texto cita requisitos y artículos que
# no son pedidos del IMPI para la persona solicitante: sólo se reporta la oposición.
ESCRITO_OPOSICION = [r"asunto\s*:\s*se (presenta|formula|interpone) oposicion", r"manifiesto (formal )?oposicion",
                     r"descripcion del tramite\s*:\s*oposicion a una solicitud", r"vengo a (formular|presentar) oposicion"]
# Párrafo estándar del IMPI: con la respuesta hay que exhibir el pago de la tarifa que el oficio indica.
PAGO_CONTESTACION = r"(efectue|realice) y exhiba el pago|articulo 29 de la tarifa|realizar el pago de la tarifa correspondiente"


class ErrorLectura(Exception):
    """Error con mensaje claro para la persona usuaria."""


# ---------------------------------------------------------------- normalización

def _plano(c: str) -> str:
    d = unicodedata.normalize("NFKD", c)
    return "".join(x for x in d if not unicodedata.combining(x)).lower()


def normalizar_con_mapa(texto: str) -> tuple[str, list[int]]:
    """Minúsculas, sin acentos, espacios colapsados y guiones de corte unidos.

    Devuelve el texto normalizado y, para cada carácter, su índice en el original.
    """
    texto = texto.replace("­", "")
    out, mapa, prev_esp = [], [], True
    i, n = 0, len(texto)
    while i < n:
        c = texto[i]
        if c == "-" and i + 1 < n and texto[i + 1] == "\n":   # palabra cortada al final de línea
            i += 2
            continue
        if c.isspace():
            if not prev_esp:
                out.append(" ")
                mapa.append(i)
            prev_esp = True
        else:
            for x in _plano(c):
                out.append(x)
                mapa.append(i)
            prev_esp = False
        i += 1
    while out and out[-1] == " ":
        out.pop()
        mapa.pop()
    return "".join(out), mapa


def normalizar(texto: str) -> str:
    return normalizar_con_mapa(texto)[0]


def patron_de_frase(frase: str) -> re.Pattern:
    """Frase del catálogo → regex. '…' (o '...') significa 'hasta 120 caracteres cualesquiera'."""
    partes = re.split(r"\s*(?:…|\.\.\.)\s*", normalizar(frase))
    return re.compile(r".{0,120}?".join(re.escape(p) for p in partes if p))


# ---------------------------------------------------------------- entrada

def texto_de_pdf(datos: bytes) -> str:
    if len(datos) > MAX_BYTES_PDF:
        raise ErrorLectura(f"El PDF pesa más de {MAX_BYTES_PDF // (1024 * 1024)} MB. Sube sólo el oficio, por favor.")
    try:
        lector = PdfReader(io.BytesIO(datos))
        texto = "\n".join((p.extract_text() or "") for p in lector.pages)
    except Exception as e:  # pypdf lanza varios tipos
        raise ErrorLectura("No pudimos abrir ese PDF. Revisa que sea el oficio y que no esté dañado.") from e
    if len(texto.strip()) < MIN_CARACTERES_PDF:
        raise ErrorLectura("Este PDF parece escaneado (es una imagen y no trae texto). "
                           "Copia el texto del oficio y pégalo en el cuadro de texto.")
    return validar_texto(texto)


def validar_texto(texto: str) -> str:
    if len(texto) > MAX_CARACTERES:
        raise ErrorLectura(f"El texto es demasiado largo (más de {MAX_CARACTERES:,} caracteres). "
                           "Pega sólo el oficio.")
    if len(texto.strip()) < 50:
        raise ErrorLectura("El texto es muy corto. Pega el oficio completo.")
    return texto


# ---------------------------------------------------------------- resultado

@dataclass
class Hallazgo:
    id: str
    frase_oficio: str
    posicion: int


@dataclass
class Anterioridad:
    tipo: str          # registro / solicitud / expediente
    numero: str
    denominacion: str
    texto: str         # tal como aparece en el oficio


@dataclass
class Lectura:
    hallazgos: list[Hallazgo] = field(default_factory=list)
    no_reconocidos: list[str] = field(default_factory=list)
    expediente: Optional[str] = None
    numero_oficio: Optional[str] = None
    fecha_oficio: Optional[date] = None
    medio_notificacion: Optional[str] = None
    fecha_notificacion: Optional[date] = None
    fecha_solicitud: Optional[date] = None
    denominacion: Optional[str] = None
    titular: Optional[str] = None
    clase: Optional[int] = None   # clase de Niza: 1-34 productos, 35-45 servicios
    anterioridades: list[Anterioridad] = field(default_factory=list)
    es_escrito_oposicion: bool = False  # el documento es la oposición de un tercero, no un oficio del IMPI
    pide_pago_contestacion: bool = False  # el oficio pide exhibir el pago de la tarifa junto con la respuesta

    @property
    def ids(self) -> list[str]:
        return [h.id for h in self.hallazgos]

    def fechas(self) -> set[date]:
        return {d for d in (self.fecha_oficio, self.fecha_notificacion, self.fecha_solicitud) if d}


# ---------------------------------------------------------------- extracción

RE_FECHA = r"(\d{1,2})(?:\s*o\.?|°)?\s+de\s+(" + "|".join(MESES) + r")\s+(?:de|del)\s+(\d{4})"


def _fecha(m: re.Match) -> Optional[date]:
    try:
        return date(int(m.group(3)), MESES[m.group(2)], int(m.group(1)))
    except ValueError:
        return None


def _extraer_datos(original: str, norm: str, mapa: list[int], lec: Lectura) -> None:
    def orig(a: int, b: int) -> str:
        return original[mapa[a]: mapa[b - 1] + 1]

    m = re.search(r"expediente\s*\(?(?:de marca\s*)?\)?\s*(?:n(?:um|o)?\.?|numero)?\s*:?\s*(\d{5,9})\b", norm)
    if m:
        lec.expediente = m.group(1)
    m = re.search(r"oficio\s*(?:n(?:um|o)\.?|numero)\s*:?\s*([a-z0-9][a-z0-9/\-.]{3,40}[a-z0-9])", norm)
    if m:
        lec.numero_oficio = orig(m.start(1), m.end(1)).upper()
    else:  # código de barras del oficio (p. ej. "A20261234567B" / "ABC 20261234567")
        m = re.search(r"\ba(20\d{9})b\b|\b[a-z]{3}\s+(20\d{9})\b", norm)
        if m:
            lec.numero_oficio = m.group(1) or m.group(2)
    m = re.search(r"\ba\s+" + RE_FECHA, norm)
    if m:
        lec.fecha_oficio = _fecha(m)
    m = re.search(r"fecha de presentacion(?: de la solicitud)?\s*:?\s*" + RE_FECHA, norm)
    if m:
        lec.fecha_solicitud = _fecha(m)
    m = re.search(r"notificad[oa][^.]{0,80}?" + RE_FECHA, norm)
    if m:
        lec.fecha_notificacion = _fecha(m)
        tramo = norm[max(0, m.start() - 60): m.end() + 60]
        for clave, pat in (("electronica", r"electronic|portal|tablero"), ("gaceta", r"gaceta"),
                           ("personal", r"personal"), ("correo", r"correo certificado|mensajeria")):
            if re.search(pat, tramo):
                lec.medio_notificacion = clave
                break
    m = re.search(r"(?:denominacion|signo|marca)\s+(?:solicitad[oa]\s*)?:?\s*[\"“«]([^\"”»]{1,60})[\"”»]", norm)
    if m:
        lec.denominacion = " ".join(orig(m.start(1), m.end(1)).split())
    else:
        m = re.search(r"(?im)^\s*signo distintivo\s*:\s*([^\n]{1,80})", original)
        if m:
            lec.denominacion = " ".join(m.group(1).split()).rstrip(" .")
    m = re.search(r"\bclase\s*(?:internacional\s*)?:?\s*(\d{1,2})\b", norm)
    if m and 1 <= int(m.group(1)) <= 45:
        lec.clase = int(m.group(1))
    m = re.search(r"(?im)^\s*titular\s*:\s*([^\n(]{3,80})", original)
    if m:
        lec.titular = " ".join(m.group(1).split()).rstrip(" ,.;")
    vistos = set()
    for m in re.finditer(r"\b(registro|solicitud|expediente)\s*(?:de marca\s*)?(?:n(?:um|o)?\.?|numero)?\s*:?\s*"
                         r"(\d{5,9})\s*[,;:\-–]?\s*(?:correspondiente a la marca|de la marca|marca|denominacion)?\s*:?\s*"
                         r"[\"“«]([^\"”»]{1,60})[\"”»]", norm):
        if m.group(2) == lec.expediente or m.group(2) in vistos:
            continue
        vistos.add(m.group(2))
        lec.anterioridades.append(Anterioridad(m.group(1), m.group(2), " ".join(orig(m.start(3), m.end(3)).split()),
                                               " ".join(orig(m.start(), m.end()).split())))
    # Estilo del IMPI: "EL REGISTRO DE MARCA 1234567 NOMBRE, TODA VEZ QUE…" (sin comillas)
    for m in re.finditer(r"\b(registro|solicitud)\s+de\s+marca\s+(?:n(?:um|o)?\.?\s*)?(\d{5,9})\s+"
                         r"([^,;\n]{1,60}?)\s*(?:,|;|\btoda vez\b|\by dise)", norm):
        if m.group(2) == lec.expediente or m.group(2) in vistos:
            continue
        vistos.add(m.group(2))
        lec.anterioridades.append(Anterioridad(m.group(1), m.group(2), " ".join(orig(m.start(3), m.end(3)).split()),
                                               " ".join(orig(m.start(), m.end()).split())))


def _parrafos(norm: str) -> list[tuple[int, int]]:
    """Cortes por oración: suficientes para ubicar pedidos sin reconocer."""
    cortes, inicio = [], 0
    for m in re.finditer(r"(?<=[.;:])\s", norm):
        cortes.append((inicio, m.start()))
        inicio = m.end()
    cortes.append((inicio, len(norm)))
    return cortes


def leer(texto: str, catalogo: Optional[Catalogo] = None) -> Lectura:
    catalogo = catalogo or cargar_catalogo()
    norm, mapa = normalizar_con_mapa(texto)
    lec = Lectura()
    cubiertos: list[tuple[int, int]] = []
    for req in catalogo.requerimientos:
        mejor = None
        for frase in req.frases:
            for m in patron_de_frase(frase).finditer(norm):
                cubiertos.append((m.start(), m.end()))
                if mejor is None or m.start() < mejor.start():
                    mejor = m
        if mejor:
            lec.hallazgos.append(Hallazgo(req.id, texto[mapa[mejor.start()]: mapa[mejor.end() - 1] + 1],
                                          mejor.start()))
    lec.hallazgos.sort(key=lambda h: h.posicion)

    # Un pedido ("deberá…", "se le requiere…") se considera explicado si en esa oración o en las dos
    # anteriores hay una frase del catálogo. Si no, se reporta como no reconocido.
    # Bloques "se le requiere: Indicar… / 1.- Presentar…": cada pedido (numerado o no) es una unidad.
    bloques = []
    for m in re.finditer(r"se le requiere\s*:", norm):
        fin = re.search(FIN_BLOQUE, norm[m.end():])
        bloques.append((m.end(), m.end() + fin.start() if fin else len(norm)))
    for ini, fin in bloques:
        cortes = sorted(set([ini] + [ini + x.start() + 1 for x in re.finditer(r"\s\d{1,2}\s?\.?-\s", norm[ini:fin])] + [fin]))
        for x, y in zip(cortes, cortes[1:]):
            if len(norm[x:y].strip()) < 12 or any(re.search(t, norm[x:y]) for t in TRAMITE[:4]):
                continue
            if not any(c < y and x < d for c, d in cubiertos):
                lec.no_reconocidos.append(" ".join(texto[mapa[x]: mapa[y - 1] + 1].split())[:400])

    oraciones = _parrafos(norm)
    for i, (a, b) in enumerate(oraciones):
        frag = norm[a:b]
        if any(x <= a < y or a <= x <= b + 1 for x, y in bloques):
            continue  # dentro de un bloque ya revisado, o la frase de entrada "se le requiere:"
        if not any(re.search(s, frag) for s in SENALES):
            continue
        if any(re.search(t, frag) for t in TRAMITE):
            continue
        desde = oraciones[max(0, i - 2)][0]
        if any(x < b and desde < y for x, y in cubiertos):
            continue
        lec.no_reconocidos.append(texto[mapa[a]: mapa[b - 1] + 1].strip())

    if any(re.search(x, norm) for x in ESCRITO_OPOSICION):
        lec.es_escrito_oposicion = True
        lec.hallazgos = [h for h in lec.hallazgos if h.id == "oposicion"] or [
            Hallazgo("oposicion", "escrito de oposición", 0)]
        lec.no_reconocidos = []
    _extraer_datos(texto, norm, mapa, lec)
    lec.pide_pago_contestacion = bool(re.search(PAGO_CONTESTACION, norm))
    return lec
