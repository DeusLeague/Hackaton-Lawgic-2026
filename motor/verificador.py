"""Verificador: revisa el escrito y la guía antes de exportar. Si algo falla, sólo sale como borrador.

Comprueba que:
1. todo "artículo N" (y cada fracción) mencionado existe en el catálogo, para la Ley o el Reglamento que se nombra;
   en el escrito, además, debe estar citado en los requerimientos y rutas elegidos (no basta con que exista);
2. toda cita textual mostrada existe literal en fuentes/ (en la página citada);
3. toda fecha, escrita o numérica, existe y coincide con una del motor de plazos, del documento o declarada por ti;
4. no queda ningún [[hueco]] sin llenar, ni texto de relleno en su lugar.

Las contradicciones del escrito con el oficio y con tus respuestas se revisan en motor/revision.py.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date

from motor.catalogo import RE_HUECO, Cita, articulos_citables
from motor.fuentes import cargar
from motor.plazos import FECHA_TRANSITORIO, inicio_reglamento

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
RE_ART = re.compile(
    r"\b(?:art(?:iculos?|s?\.?)|numeral(?:es)?|precepto)\s+(\d+(?:\s*bis)?(?:\s*(?:,|y|e|-|al)\s*\d+(?:\s*bis)?)*)"
    r"(?:,?\s*(?:fraccion(?:es)?|fracc?s?\.)\s+([ivxl]+(?:\s*bis)?(?:(?:\s*,\s*|\s+[ye]\s+)[ivxl]+(?:\s*bis)?\b)*))?",
    re.IGNORECASE)
RE_FRACCION_ANTES = re.compile(r"\b(?:fraccion(?:es)?|fracc?s?\.)\s+([ivxl]+(?:\s*bis)?)\s+(?:del|de los)\s+$")
RE_FECHA_LARGA = re.compile(r"\b(\d{1,2})(?:o\.?|°)? del? (" + "|".join(MESES) + r")(?: del?|,) (\d{4})\b")
# 31/12/2026, 31-12-26, 31.12.2026 y 2026-12-31
RE_FECHA_NUM = re.compile(r"(?<![\d/.\-])(?:(\d{1,2})([/.\-])(\d{1,2})\2(\d{4}|\d{2})|(\d{4})-(\d{1,2})-(\d{1,2}))(?![\d/\-])")
RE_RELLENO = re.compile(r"_{4,}|\bx{3,}\b|\bpor (?:definir|completar|confirmar)\b|\blorem ipsum\b|(?<!\[)\[(?!\[|PENDIENTE:)[^\]\[]*\]|"
                        r"\((?:argumentos|pruebas|resumen)[^)]*\)", re.IGNORECASE)
RE_FECHA_CORTA = re.compile(r"\b(\d{2})-(" + "|".join(m[:3] for m in MESES) + r")-(\d{4})\b")


def _plano(t: str) -> str:
    d = unicodedata.normalize("NFKD", t)
    return "".join(c for c in d if not unicodedata.combining(c)).lower()


@dataclass
class Resultado:
    articulos: list[str] = field(default_factory=list)
    citas: list[str] = field(default_factory=list)
    fechas: list[str] = field(default_factory=list)
    huecos: list[str] = field(default_factory=list)
    relleno: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not (self.articulos or self.citas or self.fechas or self.huecos or self.relleno)

    def motivos(self) -> list[str]:
        out = []
        out += [f"Artículo no respaldado por el catálogo: {x}" for x in self.articulos]
        out += [f"Cita que no aparece literal en la fuente: {x}" for x in self.citas]
        out += [f"Fecha que no sale del motor ni del documento: {x}" for x in self.fechas]
        if self.huecos:
            out.append("Faltan datos: " + ", ".join(f"[[{h}]]" for h in self.huecos))
        out += [f"Texto de relleno sin sustituir: {x}" for x in self.relleno]
        return out


def _normal(x: str) -> str:
    return x.replace(" ", "").upper()


def revisar_articulos(texto: str, aplicables: set | None = None) -> list[str]:
    """Menciones de artículos que el catálogo no respalda o, si se da `aplicables`, ajenas a lo que se contesta."""
    validos = articulos_citables() if aplicables is None else aplicables
    plano = _plano(texto)
    malos = []
    for m in RE_ART.finditer(plano):
        resto = plano[m.end(): m.end() + 160]
        corte = re.search(r"\bart(?:iculos?|s?\.)\s+\d", resto)
        if corte:
            resto = resto[: corte.start()]
        i_reg, i_ley = resto.find("reglamento"), resto.find("ley")
        if i_reg == -1 and i_ley == -1:
            malos.append(m.group(0) + " (no dice si es de la Ley o del Reglamento)")
            continue
        fuente = "Reg_LFPPI" if i_reg != -1 and (i_ley == -1 or i_reg <= i_ley) else "LFPPI"
        numeros = re.findall(r"\d+(?:\s*bis)?", m.group(1))
        antes = RE_FRACCION_ANTES.search(plano[max(0, m.start() - 40): m.start()])  # "fracción IV del artículo 173"
        lista = m.group(2) or (antes.group(1) if antes else None)
        fracciones = [_normal(x) for x in re.split(r",|\s[ye]\s", lista) if x.strip()] if lista else [None]
        for n in numeros:
            n = n.replace(" ", "").replace("bis", " Bis")
            # la fracción acompaña al último número citado ("artículos 225 y 173, fracción IV")
            for fraccion in (fracciones if n == numeros[-1].replace(" ", "").replace("bis", " Bis") else [None]):
                ok = any(f == fuente and a == n and (fraccion is None or _normal(fr or "") == fraccion)
                         for f, a, fr in validos)
                if not ok:
                    ley = "del Reglamento" if fuente == "Reg_LFPPI" else "de la Ley"
                    malos.append(f"art. {n}{', fr. ' + fraccion if fraccion else ''} {ley}"
                                 + ("" if aplicables is None else " (no corresponde a lo que contestas)"))
    return malos


def revisar_citas(citas: list[Cita]) -> list[str]:
    return [f"{c.referencia()}: {c.texto[:60]}…" for c in citas
            if c.pagina not in cargar(c.fuente).buscar(c.texto)]


def fechas_en(texto: str) -> list[date]:
    plano = _plano(texto)
    out = []
    for m in RE_FECHA_LARGA.finditer(plano):
        try:
            out.append(date(int(m.group(3)), MESES.index(m.group(2)) + 1, int(m.group(1))))
        except ValueError:
            out.append(date.min)
    for m in RE_FECHA_CORTA.finditer(plano):
        idx = [x[:3] for x in MESES].index(m.group(2)) + 1
        try:
            out.append(date(int(m.group(3)), idx, int(m.group(1))))
        except ValueError:
            out.append(date.min)
    for m in RE_FECHA_NUM.finditer(plano):
        if m.group(5):
            a, me, di = m.group(5), m.group(6), m.group(7)
        else:
            di, me, a = m.group(1), m.group(3), m.group(4)
        try:
            out.append(date(int(a) + (2000 if len(a) == 2 else 0), int(me), int(di)))
        except ValueError:
            out.append(date.min)
    return out


def revisar_fechas(texto: str, permitidas: set[date]) -> list[str]:
    permitidas = set(permitidas) | {FECHA_TRANSITORIO, inicio_reglamento()}
    return sorted({"una fecha que no existe en el calendario" if d == date.min else d.isoformat()
                   for d in fechas_en(texto) if d not in permitidas})


def verificar(texto_escrito: str, textos_guia: list[str], citas: list[Cita], fechas_permitidas: set[date],
              cuerpo: str = "", aplicables: set | None = None) -> Resultado:
    """`cuerpo` es sólo lo que se firma: ahí los artículos deben corresponder a lo que se contesta (`aplicables`)."""
    r = Resultado()
    r.articulos = sorted(set(revisar_articulos(texto_escrito) + [x for t in textos_guia for x in revisar_articulos(t)]
                             + (revisar_articulos(cuerpo, aplicables) if aplicables is not None else [])))
    r.citas = revisar_citas(citas)
    r.fechas = revisar_fechas(texto_escrito, fechas_permitidas)
    r.huecos = sorted(set(RE_HUECO.findall(texto_escrito)))
    r.relleno = sorted({m.group(0) for m in RE_RELLENO.finditer(cuerpo)})
    return r
