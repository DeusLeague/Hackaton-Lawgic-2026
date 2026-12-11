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

# ---- Pedidos. Cada obligación de una oración se revisa por separado: que una frase del catálogo explique una
# no explica las demás (hallazgo 2 de la auditoría). Todo se busca sobre el texto normalizado (sin acentos).
SENALES = [r"se (?:le )?(?:requiere|solicita|previene)", r"\bdebe(?:ra|ran|n)?\b", r"se le (?:concede|otorga) un plazo",
           r"manifieste lo que a su derecho convenga", r"\bsubsane\b", r"\bsirvase\b", r"\btendra que\b",
           r"(?:es|resulta|sera) necesari[oa]"]
_INFINITIVOS = ("presentar exhibir anexar acompanar adjuntar acreditar aclarar indicar senalar precisar corregir subsanar "
                "limitar proporcionar remitir manifestar especificar reponer sustituir modificar eliminar excluir "
                "demostrar comprobar ratificar traducir adecuar cumplir completar entregar aportar designar declarar "
                "describir reclasificar pagar cubrir efectuar realizar contestar justificar inscribir solicitar obtener "
                "legalizar apostillar firmar renunciar retirar incluir ajustar").split()
_SUBJUNTIVOS = ("exhiba anexe acompane adjunte acredite aclare indique senale precise corrija subsane limite proporcione "
                "remita manifieste especifique reponga sustituya modifique elimine excluya demuestre compruebe ratifique "
                "traduzca adecue cumpla complete entregue aporte designe declare describa reclasifique pague cubra efectue "
                "realice conteste justifique inscriba solicite obtenga legalice apostille renuncie retire incluya "
                "ajuste").split()
_INF = r"(?:" + "|".join(_INFINITIVOS) + r")(?:lo|la|los|las|se|le)?"
# "presente" sólo cuenta como verbo si lo sigue su objeto ("presente el convenio", no "la notificación del presente").
_VERBO = (r"(?:" + _INF + r"|(?:" + "|".join(_SUBJUNTIVOS) + r")|presente(?=\s(?:el|la|los|las|un|una|su|sus|copia|"
          r"original|nuev[oa]s?|documento|escrito)\b))\b")
_NEXO = r"(?:(?:de|a|que|para|tambien|ademas|igualmente|asimismo|debera|usted|en su caso|por escrito),?\s+)*"
RE_PEDIDO = re.compile(
    r"(?:\bdebe(?:ra|ran|n)?\b|\bpara que\b|\b(?:efecto|fin) de que\b|\bsirvase\b|\btendra que\b|\bnecesari[oa]\b|"
    r"\bse (?:le )?(?:requiere|solicita|previene)\b|[,;]|\b[ye]\b|\basi como\b|\bademas\b|\basimismo\b)\s+"
    + _NEXO + r"(" + _VERBO + r")")
RE_PEDIDO_NOMINAL = re.compile(r"\bse (?:le )?(?:requiere|solicita)\s+((?:el|la|los|las|un|una|copia|original|su|sus)\s)")
RE_PEDIDO_BLOQUE = re.compile(r"(?:^|[.;:,)\-]\s*|\b[ye]\s+|\basi como\s+|\bademas\s+|\basimismo,?\s+)" + _NEXO
                              + r"(" + _VERBO + r")")
RE_NUMERAL = re.compile(r"(?<!\S)(?:\d{1,2}\s?(?:\.-|\.|\)|-)|[a-h]\)|[ivx]{1,4}\s?(?:\.-|\.|\)))\s")
# Pedidos de trámite, comunes a casi todo oficio: contestar, manifestar lo que convenga, pagar la tarifa.
TRAMITE = re.compile(
    r"manifest\w+ (?:por escrito )?lo que a su derecho|manifieste lo que a su derecho|"
    r"cumpl\w+ (?:con )?(?:lo|los? siguientes?|el|los|dichos?|estos?|tales)\s?(?:requ|antes|anterior|siguientes?|senalad|solicitad)?|"
    r"(?:efectu|reali[zc]|exhib|presentar?e?|cubr|pag|acompan|anex)\w*(?: y exhib\w+)? (?:el |su |la |del )*"
    r"(?:pago|comprobante de(?:l)? pago|tarifa|importe)|"
    r"(?:presentar?e?|exhib\w+|ofrec\w+) las pruebas|"
    r"(?:contest\w+|presentar?e?) (?:el presente|este oficio|su (?:respuesta|contestacion|escrito)|(?:la |una )?(?:respuesta|contestacion))")
# Pedido que sólo remite a lo ya dicho ("deberá indicarla", "subsane dicha omisión").
ANAFORA = re.compile(r"^\w+r(?:lo|la|los|las)\b|^\w+\s+(?:dich[oa]s?|lo (?:anterior|requerido|senalado|solicitado)|"
                     r"l[ao]s? (?:omision(?:es)?|irregularidad(?:es)?|requisitos?|deficiencias?)|"
                     r"tal(?:es)?|est[aeo]s?|el requerimiento)\b")
# Objeto propio de cada requerimiento: explica un pedido si ese requerimiento ya se leyó en las oraciones vecinas.
OBJETO = {"forma_productos_servicios": r"productos?|servicios?",
          "forma_datos_solicitud": r"ubicacion|domicilio|establecimiento|primer uso|traduc|translitera|idioma|termino",
          "personalidad": r"poder|personalidad|facultades", "prioridad": r"prioridad|pais de origen",
          "falta_pago": r"pago|tarifa", "oposicion": r"oposicion", "alegatos_229": r"alegatos"}
# Temas que el catálogo no cubre. Si un pedido (o una omisión señalada) los toca, siempre se reporta.
TEMAS_SIN_CUBRIR = re.compile(
    r"cotitular|convenio|reglas de uso|marca colectiva|derechos? de autor|reserva de derechos|retrato|seudonimo|"
    r"denominacion de origen|indicacion geografica|certificad|\bpermiso|autorizacion|cesion|acta constitutiva|"
    r"apostill|legalizacion|renunci|desist|reclasific|clase (?:correcta|que corresponda)|"
    r"nuev[oa]s? (?:reproduccion|representacion|etiqueta|ejemplar|diseno)")
OMISION = re.compile(r"\bomiti|\bomision|\bfalta\b|\bfaltante|\bno (?:se )?(?:exhib|acompan|present|anex|adjunt|acredit|obra)|"
                     r"\bcarece|hace falta|indispensable|\bnecesari[oa]|\bpendiente de")
FIN_BLOQUE = r"una vez que cumpla|ahora bien|se firma con fundamento|atentamente"

# ---- Qué documento es. Escrito de oposición de un tercero: su texto cita artículos que no son pedidos del IMPI.
ESCRITO_OPOSICION = [r"asunto\s*:\s*se (presenta|formula|interpone) oposicion", r"manifiesto (formal )?oposicion",
                     r"descripcion del tramite\s*:\s*oposicion a una solicitud", r"vengo a (formular|presentar) oposicion"]
# Si además habla la autoridad, es un oficio que cita una oposición: no se borra ningún otro hallazgo.
VOZ_AUTORIDAD = (r"se le (?:requiere|concede|otorga|comunica|previene|informa|manifiesta)|esta (?:h\. )?autoridad (?:advierte|"
                 r"estima|considera|determina)|oficio num|direccion divisional de marcas\s+(?:folio|coordinacion|subdireccion)")
FUERA_DE_ALCANCE = [
    ("una negativa de registro (una resolución, no un requerimiento)",
     r"se niega (?:el|la|su) (?:registro|solicitud)|negativa de(?:l)? registro|resuelve\W+(?:primero\W+)?(?:se )?nieg|"
     r"(?:resuelve|procede|procedente|resuelto) negar|asunto\s*:[^.:]{0,60}\b(?:negativa|se niega)"),
    ("un trámite de renovación o de declaración de uso",
     r"asunto\s*:[^.:]{0,60}\b(?:renovacion|declaracion de uso)|solicitud de renovacion|renovacion del registro|"
     r"declaracion de uso real"),
    ("un título o la concesión de un registro",
     r"asunto\s*:[^.:]{0,60}\btitulo de (?:registro|marca)|titulo de registro de marca|se (?:otorga|concede) el registro"),
    ("un acuse de presentación", r"acuse (?:electronico|de presentacion|de recibo de (?:la |su )?solicitud)"),
    ("un procedimiento distinto del registro de marca",
     r"asunto\s*:[^.:]{0,60}\b(?:nulidad|caducidad|cancelacion|infraccion|licencia|transmision|patente|modelo de utilidad|"
     r"diseno industrial)|solicitud de patente|declaracion administrativa de infraccion"),
]
ORIGEN_IMPI = (r"instituto mexicano de la propiedad industrial|proteccion a la propiedad industrial|"
               r"direccion divisional de marcas")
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


def paginas_sin_texto(datos: bytes) -> list[int]:
    """Páginas (base 1) de las que no se pudo leer texto: ahí puede haber un pedido que no vimos."""
    return [i for i, p in enumerate(PdfReader(io.BytesIO(datos)).pages, 1) if len((p.extract_text() or "").strip()) < 20]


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
    fuera_de_alcance: Optional[str] = None  # qué es el documento, si no es un requerimiento del registro de marca
    origen_dudoso: bool = False  # nada en el texto indica que venga del IMPI
    pedidos: list[str] = field(default_factory=list)  # cada obligación leída y explicada por el catálogo
    paginas_sin_texto: list[int] = field(default_factory=list)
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


def _clasificar(norm: str) -> tuple[bool, Optional[str], bool]:
    """(es el escrito de oposición de un tercero, qué es si está fuera de alcance, origen dudoso)."""
    oposicion = any(re.search(x, norm) for x in ESCRITO_OPOSICION) and not re.search(VOZ_AUTORIDAD, norm)
    fuera = None if oposicion else next((que for que, pat in FUERA_DE_ALCANCE if re.search(pat, norm)), None)
    return oposicion, fuera, not (oposicion or re.search(ORIGEN_IMPI, norm))


def _clausulas(norm: str, a: int, b: int, en_bloque: bool) -> list[tuple[int, int]]:
    """Obligaciones dentro de norm[a:b], una por verbo coordinado ("precisar… y exhibir…" son dos)."""
    frag = norm[a:b]
    if en_bloque:
        inicios = [m.start(1) for m in RE_PEDIDO_BLOQUE.finditer(frag)]
        inicios = [0] + [i for i in inicios if frag[:i].strip() and i > 3]
    else:
        inicios = sorted({m.start(1) for r in (RE_PEDIDO, RE_PEDIDO_NOMINAL) for m in r.finditer(frag)})
    return [(a + x, a + y) for x, y in zip(inicios, inicios[1:] + [len(frag)])]


def leer(texto: str, catalogo: Optional[Catalogo] = None) -> Lectura:
    catalogo = catalogo or cargar_catalogo()
    norm, mapa = normalizar_con_mapa(texto)
    lec = Lectura()
    cubiertos: list[tuple[int, int, str]] = []
    for req in catalogo.requerimientos:
        mejor = None
        for frase in req.frases:
            for m in patron_de_frase(frase).finditer(norm):
                cubiertos.append((m.start(), m.end(), req.id))
                if mejor is None or m.start() < mejor.start():
                    mejor = m
        if mejor:
            lec.hallazgos.append(Hallazgo(req.id, texto[mapa[mejor.start()]: mapa[mejor.end() - 1] + 1],
                                          mejor.start()))
    lec.hallazgos.sort(key=lambda h: h.posicion)

    def literal(x: int, y: int) -> str:
        return " ".join(texto[mapa[x]: mapa[y - 1] + 1].split())[:400]

    def anotar(lista: list[str], t: str) -> None:
        if t not in lista:
            lista.append(t)

    def revisar(x: int, y: int, desde: int, hasta: int) -> None:
        """Una obligación (norm[x:y]) con su contexto (desde, hasta): explicada, de trámite o no reconocida."""
        cl = norm[x:y].strip(" ,;.")
        if TRAMITE.match(cl) and not TEMAS_SIN_CUBRIR.search(cl):
            return
        if len(cl) < 12 and not ANAFORA.match(cl):  # "efectúe y (exhiba el pago)": el objeto viene en la siguiente
            return
        cerca = {i for c, d, i in cubiertos if c < hasta and desde < d}
        explicado = not TEMAS_SIN_CUBRIR.search(cl) and (
            any(c < y and x < d for c, d, _ in cubiertos)
            or (bool(ANAFORA.match(cl)) and bool(cerca))
            or any(re.search(OBJETO[i], cl) for i in cerca if i in OBJETO))
        anotar(lec.pedidos if explicado else lec.no_reconocidos, literal(x, y))

    # Bloques "se le requiere: Indicar… / 1.- Presentar…": cada pedido (numerado o no) es una unidad.
    bloques = []
    for m in re.finditer(r"se le requiere(?: lo siguiente)?\s*:", norm):
        fin = re.search(FIN_BLOQUE, norm[m.end():])
        bloques.append((m.end(), m.end() + fin.start() if fin else len(norm)))
    for ini, fin in bloques:
        cortes = sorted({ini, fin} | {ini + x.start() for x in RE_NUMERAL.finditer(norm[ini:fin])})
        for x, y in zip(cortes, cortes[1:]):
            num = RE_NUMERAL.match(norm[x:y].lstrip())
            x += len(norm[x:y]) - len(norm[x:y].lstrip()) + (num.end() if num else 0)
            if len(norm[x:y].strip()) < 12 or re.search(r"apercib|se tendra por abandonada|plazo de dos meses", norm[x:y]):
                continue
            for c, d in _clausulas(norm, x, y, True):
                revisar(c, d, ini, fin)

    oraciones = _parrafos(norm)
    for i, (a, b) in enumerate(oraciones):
        if any(x <= a < y or a <= x <= b + 1 for x, y in bloques):
            continue  # dentro de un bloque ya revisado, o la frase de entrada "se le requiere:"
        frag = norm[a:b]
        if any(re.search(s, frag) for s in SENALES):
            for c, d in _clausulas(norm, a, b, False):
                revisar(c, d, oraciones[max(0, i - 2)][0], b)
        if (TEMAS_SIN_CUBRIR.search(frag) and OMISION.search(frag)
                and not any(normalizar(t)[:60] in frag for t in lec.no_reconocidos)):
            anotar(lec.no_reconocidos, literal(a, b))

    lec.es_escrito_oposicion, lec.fuera_de_alcance, lec.origen_dudoso = _clasificar(norm)
    if any(re.search(x, norm) for x in ESCRITO_OPOSICION) and "oposicion" not in lec.ids:
        lec.hallazgos.append(Hallazgo("oposicion", "escrito de oposición", 0))
    if lec.es_escrito_oposicion:  # sólo aquí se descarta lo demás: nada en el documento lo pide el IMPI
        lec.hallazgos = [h for h in lec.hallazgos if h.id == "oposicion"]
        lec.no_reconocidos, lec.pedidos = [], []
    _extraer_datos(texto, norm, mapa, lec)
    lec.pide_pago_contestacion = bool(re.search(PAGO_CONTESTACION, norm))
    return lec
