"""Verificador: revisa el escrito y la guía antes de exportar. Si algo falla, sólo sale como borrador.

Comprueba que:
1. todo "artículo N" (y su fracción) mencionado existe en el catálogo, para la Ley o el Reglamento que se nombra;
2. toda cita textual mostrada existe literal en fuentes/ (en la página citada);
3. toda fecha coincide con una fecha del motor de plazos, del documento o declarada por ti;
4. no queda ningún [[hueco]] sin llenar.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date

from motor.catalogo import RE_HUECO, Cita, articulos_citables
from motor.fuentes import cargar
from motor.plazos import FECHA_TRANSITORIO

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
RE_ART = re.compile(
    r"\bart(?:iculos?|s?\.)\s+(\d+(?:\s*bis)?(?:\s*(?:,|y)\s*\d+(?:\s*bis)?)*)"
    r"(?:,?\s*fraccion(?:es)?\s+([ivxl]+(?:\s*bis)?))?", re.IGNORECASE)
RE_FECHA_LARGA = re.compile(r"\b(\d{1,2}) de (" + "|".join(MESES) + r") de (\d{4})\b")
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

    @property
    def ok(self) -> bool:
        return not (self.articulos or self.citas or self.fechas or self.huecos)

    def motivos(self) -> list[str]:
        out = []
        out += [f"Artículo no respaldado por el catálogo: {x}" for x in self.articulos]
        out += [f"Cita que no aparece literal en la fuente: {x}" for x in self.citas]
        out += [f"Fecha que no sale del motor ni del documento: {x}" for x in self.fechas]
        if self.huecos:
            out.append("Faltan datos: " + ", ".join(f"[[{h}]]" for h in self.huecos))
        return out


def revisar_articulos(texto: str) -> list[str]:
    """Devuelve las menciones de artículos que el catálogo no respalda."""
    validos = articulos_citables()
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
        fraccion = m.group(2).upper().replace(" ", "") if m.group(2) else None
        for n in numeros:
            n = n.replace(" ", "").replace("bis", " Bis")
            ok = any(f == fuente and a == n and (fraccion is None or (fr or "").replace(" ", "").upper() == fraccion)
                     for f, a, fr in validos)
            if not ok:
                malos.append(f"art. {n}{', fr. ' + fraccion if fraccion else ''} "
                             f"{'del Reglamento' if fuente == 'Reg_LFPPI' else 'de la Ley'}")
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
    return out


def revisar_fechas(texto: str, permitidas: set[date]) -> list[str]:
    permitidas = set(permitidas) | {FECHA_TRANSITORIO}
    return sorted({d.isoformat() for d in fechas_en(texto) if d not in permitidas})


def verificar(texto_escrito: str, textos_guia: list[str], citas: list[Cita], fechas_permitidas: set[date]) -> Resultado:
    r = Resultado()
    r.articulos = sorted(set(revisar_articulos(texto_escrito) + [x for t in textos_guia for x in revisar_articulos(t)]))
    r.citas = revisar_citas(citas)
    r.fechas = revisar_fechas(texto_escrito, fechas_permitidas)
    r.huecos = sorted(set(RE_HUECO.findall(texto_escrito)))
    return r
