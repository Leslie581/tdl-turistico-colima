"""Frescura del agregado geoespacial (AC-E2-04): ¿el mapa por AGEB quedó viejo respecto de las capturas de bronce?

    python -m pipeline.frescura [--max-dias 7]     # JSON; código 0 si está vigente, 4 si está desactualizado

Compara ``fecha_referencia`` de ``data/oro/manzanillo_oferta_ageb.meta.json`` con la captura más reciente de ``data/bronce/denue/``.
Solo lee archivos (stdlib): NO necesita geopandas, así que la captura diaria y el tablero pueden usarlo. Umbral documentado:
``DIAS_MAX_ANTIGUEDAD`` = 7 días (el mapa puede atrasarse hasta una semana respecto de la última captura sin aviso; más allá se avisa).
Un agregado desactualizado no es un error de datos: es un aviso, porque el agregado solo se regenera donde hay librerías geoespaciales.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from .config import RAIZ

DIAS_MAX_ANTIGUEDAD = 7
FICHA_AGREGADO = Path("data") / "oro" / "manzanillo_oferta_ageb.meta.json"
BRONCE_DENUE = Path("data") / "bronce" / "denue"


def ultima_captura(raiz: Path = RAIZ) -> "str | None":
    carpetas = sorted(p.name for p in (Path(raiz) / BRONCE_DENUE).glob("*") if p.is_dir() and re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.name))
    return carpetas[-1] if carpetas else None


def frescura_agregado(raiz: Path = RAIZ, max_dias: int = DIAS_MAX_ANTIGUEDAD) -> dict:
    """``vigente`` es True si la referencia del agregado no es anterior a la última captura por más de ``max_dias`` días."""
    raiz = Path(raiz)
    ficha = raiz / FICHA_AGREGADO
    ultima = ultima_captura(raiz)
    if not ficha.is_file() or ultima is None:
        return {"vigente": None, "motivo": "sin agregado geoespacial o sin capturas de bronce", "limite_dias": max_dias}
    ref = json.loads(ficha.read_text(encoding="utf-8"))["fecha_referencia"]
    dias = (date.fromisoformat(ultima) - date.fromisoformat(ref)).days
    vigente = dias <= max_dias
    return {"vigente": vigente, "fecha_referencia": ref, "ultima_captura_bronce": ultima, "dias_de_atraso": dias, "limite_dias": max_dias,
            "mensaje": ("" if vigente else f"El mapa por AGEB usa la captura del {ref}, {dias} días anterior a la última captura de bronce ({ultima}); "
                                          f"el límite es {max_dias}. Se regenera con `python -m pipeline.ejecutar --geoespacial si` (requiere requirements-lab.txt).")}


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--max-dias", type=int, default=DIAS_MAX_ANTIGUEDAD)
    r = frescura_agregado(max_dias=ap.parse_args(argv).max_dias)
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 4 if r["vigente"] is False else 0


if __name__ == "__main__":
    sys.exit(main())
