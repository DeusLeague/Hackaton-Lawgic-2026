"""Acceso a las fuentes (fuentes/*.txt) y búsqueda literal de citas.

La comparación normaliza espacios y saltos de línea, y quita los encabezados de página que
la Cámara de Diputados repite en cada hoja. Nada más: no se ignoran acentos ni puntuación.
"""
from __future__ import annotations

import re
import unicodedata
from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / "fuentes"
ARCHIVOS = {"LFPPI": "LFPPI.txt", "Reg_LFPPI": "Reg_LFPPI.txt"}
NOMBRES = {"LFPPI": "Ley Federal de Protección a la Propiedad Industrial",
           "Reg_LFPPI": "Reglamento de la Ley Federal de Protección a la Propiedad Industrial"}
CORTO = {"LFPPI": "Ley", "Reg_LFPPI": "Reglamento"}

RE_PAG = re.compile(r"^<<<PÁG (\d+)>>>$", re.MULTILINE)
RE_FOLIO = re.compile(r"^\s*\d+\s+de\s+\d+\s*$")


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFC", texto)
    return re.sub(r"\s+", " ", texto).strip()


def _quitar_encabezado(lineas: list[str]) -> list[str]:
    """Quita el bloque de encabezado repetido (termina en el folio 'N de M')."""
    for i, linea in enumerate(lineas[:14]):
        if RE_FOLIO.match(linea):
            return lineas[i + 1:]
    return lineas


@dataclass
class Fuente:
    clave: str
    texto: str            # normalizado, sin encabezados
    inicios: list[int]    # offset de inicio de cada página en `texto`
    paginas: list[int]    # número de página correspondiente a cada inicio

    def pagina_en(self, offset: int) -> int:
        return self.paginas[bisect_right(self.inicios, offset) - 1]

    def buscar(self, cita: str) -> list[int]:
        """Páginas donde empieza cada aparición literal (normalizada) de la cita."""
        aguja = normalizar(cita)
        if not aguja:
            return []
        res, i = [], self.texto.find(aguja)
        while i != -1:
            res.append(self.pagina_en(i))
            i = self.texto.find(aguja, i + 1)
        return res


@lru_cache(maxsize=None)
def cargar(clave: str) -> Fuente:
    crudo = (FUENTES / ARCHIVOS[clave]).read_text(encoding="utf-8")
    partes = RE_PAG.split(crudo)  # ['', '1', texto1, '2', texto2, ...]
    texto, inicios, paginas = "", [], []
    for num, contenido in zip(partes[1::2], partes[2::2]):
        limpio = normalizar("\n".join(_quitar_encabezado(contenido.strip("\n").splitlines())))
        if texto:
            texto += " "
        inicios.append(len(texto))
        paginas.append(int(num))
        texto += limpio
    return Fuente(clave, texto, inicios, paginas)


def disponible(clave: str) -> bool:
    return (FUENTES / ARCHIVOS[clave]).exists()
