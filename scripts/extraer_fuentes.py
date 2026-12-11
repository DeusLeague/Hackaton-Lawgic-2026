"""Extrae fuentes/*.pdf a fuentes/*.txt con un marcador <<<PÁG N>>> por página.

N es la página del PDF en base 1. Es la "página" que se cita en todo el proyecto.
Uso: python scripts/extraer_fuentes.py
"""
from pathlib import Path

from pypdf import PdfReader

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / "fuentes"


def extraer(pdf: Path) -> Path:
    lector = PdfReader(str(pdf))
    partes = []
    for i, pagina in enumerate(lector.pages, start=1):
        texto = pagina.extract_text() or ""
        partes.append(f"<<<PÁG {i}>>>\n{texto.rstrip()}\n")
    destino = pdf.with_suffix(".txt")
    destino.write_text("\n".join(partes), encoding="utf-8")
    return destino


if __name__ == "__main__":
    for pdf in sorted(FUENTES.glob("*.pdf")):
        destino = extraer(pdf)
        print(f"{pdf.name} -> {destino.name}")
