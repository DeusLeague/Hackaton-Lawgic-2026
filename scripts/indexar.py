"""Índice artículo → página y barrido de palabras clave sobre fuentes/*.txt.

Uso: python scripts/indexar.py  → escribe docs/indice_articulos.md y docs/barrido.md
"""
import re
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / "fuentes"
DOCS = RAIZ / "docs"

PALABRAS = ["requer", "plazo", "dos meses", "subsan", "manifiest", "oposición", "anterioridad",
            "impedimento", "suspens", "prioridad", "personalidad", "mandatario", "alegatos",
            "abandon", "desist", "tarifa"]

RE_PAG = re.compile(r"<<<PÁG (\d+)>>>")
RE_ART = re.compile(r"^\s*ART[ÍI]CULO\s+(\d+)\s*(BIS|TER|QU[ÁA]TER)?\s*\.?\s*[-–.]", re.IGNORECASE)


def paginas(txt: str):
    """Itera (página, línea)."""
    pag = 0
    for linea in txt.splitlines():
        m = RE_PAG.match(linea)
        if m:
            pag = int(m.group(1))
            continue
        yield pag, linea


def indexar(txt: str):
    """Devuelve lista ordenada de (artículo, página, línea_de_inicio) del articulado principal."""
    arts = []
    for pag, linea in paginas(txt):
        if re.match(r"^\s*TRANSITORIOS?\s*$", linea, re.IGNORECASE) and arts:
            arts.append(("TRANSITORIOS", pag))
            break
        m = RE_ART.match(linea)
        if m:
            arts.append((m.group(1) + (" " + m.group(2).capitalize() if m.group(2) else ""), pag))
    return arts


def articulo_de_cada_pagina(txt: str):
    """Mapa página → artículos que empiezan o continúan en esa página (para el barrido)."""
    actual, mapa = "preámbulo", defaultdict(set)
    for pag, linea in paginas(txt):
        m = RE_ART.match(linea)
        if m:
            actual = m.group(1)
        mapa[pag].add(actual)
    return mapa


def main():
    DOCS.mkdir(exist_ok=True)
    salida_idx, salida_bar = ["# Índice artículo → página (página del PDF, base 1)\n"], ["# Barrido de palabras clave\n"]
    for txt_path in sorted(FUENTES.glob("*.txt")):
        txt = txt_path.read_text(encoding="utf-8")
        arts = indexar(txt)
        salida_idx.append(f"\n## {txt_path.name} ({len(arts)} entradas)\n")
        salida_idx.append(", ".join(f"{a}→p{p}" for a, p in arts))
        salida_bar.append(f"\n## {txt_path.name}\n")
        actual = "preámbulo"
        hits = defaultdict(lambda: defaultdict(set))
        for pag, linea in paginas(txt):
            m = RE_ART.match(linea)
            if m:
                actual = m.group(1)
            low = linea.lower()
            for p in PALABRAS:
                if p in low:
                    hits[p][actual].add(pag)
        for p in PALABRAS:
            items = sorted(hits[p].items(), key=lambda kv: (not kv[0].isdigit(), int(kv[0]) if kv[0].isdigit() else 0))
            salida_bar.append(f"- **{p}**: " + "; ".join(f"art. {a} (p. {','.join(map(str, sorted(ps)))})" for a, ps in items))
    (DOCS / "indice_articulos.md").write_text("\n".join(salida_idx) + "\n", encoding="utf-8")
    (DOCS / "barrido.md").write_text("\n".join(salida_bar) + "\n", encoding="utf-8")
    print("docs/indice_articulos.md y docs/barrido.md escritos")


if __name__ == "__main__":
    main()
