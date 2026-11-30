"""Figuras PNG de E3 (matplotlib, backend Agg, sin marcas de tiempo: la misma versión de matplotlib produce los mismos bytes)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

COLOR_GRUPO = {"Integralmente Planeados": "#2a78d6", "Tradicionales": "#eb6834", "Otros": "#1baf7a"}
MARCA_GRUPO = {"Integralmente Planeados": "o", "Tradicionales": "s", "Otros": "^"}
TINTA, GRIS = "#0b0b0b", "#8a8985"
META = {"Software": None}


def _guardar(fig, ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, dpi=130, bbox_inches="tight", metadata=META)
    plt.close(fig)


def qq_mahalanobis(qq: pd.DataFrame, p: int, ruta: Path) -> None:
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    lim = float(max(qq["cuantil_chi2"].max(), qq["d2_ordenada"].max())) * 1.03
    ax.plot([0, lim], [0, lim], color=GRIS, lw=1.2, ls="--", label="Normalidad multivariada (línea de 45°)")
    ax.scatter(qq["cuantil_chi2"], qq["d2_ordenada"], s=14, color=COLOR_GRUPO["Integralmente Planeados"], alpha=0.8, label="Observaciones centro-año")
    ax.set_xlabel(f"Cuantiles teóricos de chi-cuadrada ({p} gl)")
    ax.set_ylabel("Distancia de Mahalanobis al cuadrado (ordenada)")
    ax.set_title("Q-Q de distancias de Mahalanobis (171 centro-año)", fontsize=11)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    _guardar(fig, ruta)


def sedimentacion(valores: np.ndarray, ruta: Path) -> None:
    k = np.arange(1, len(valores) + 1)
    fig, ax = plt.subplots(figsize=(5.8, 4.2))
    ax.plot(k, valores, marker="o", color=COLOR_GRUPO["Integralmente Planeados"], lw=2)
    ax.axhline(1.0, color=GRIS, ls="--", lw=1.1, label="Criterio de Kaiser (valor propio = 1)")
    for x, v in zip(k, valores, strict=True):
        ax.annotate(f"{100 * v / valores.sum():.1f} %", (x, v), textcoords="offset points", xytext=(6, 6), fontsize=8)
    ax.set_xticks(k)
    ax.set_xlabel("Componente principal")
    ax.set_ylabel("Valor propio (matriz de correlaciones)")
    ax.set_title("Gráfica de sedimentación", fontsize=11)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    _guardar(fig, ruta)


def biplot(puntajes: pd.DataFrame, cargas: pd.DataFrame, varianza: np.ndarray, etiquetas: dict, ruta: Path) -> None:
    """Puntajes de los 171 centro-año en PC1-PC2 por grupo y flechas de las cargas (escaladas para verse)."""
    fig, ax = plt.subplots(figsize=(8.2, 6.2))
    for g, d in puntajes.groupby("grupo"):
        ax.scatter(d["PC1"], d["PC2"], s=22, color=COLOR_GRUPO[g], marker=MARCA_GRUPO[g], alpha=0.65, label=f"{g} ({d['centro'].nunique()} centros)")
    escala = 0.7 * min(np.abs(puntajes["PC1"]).max(), np.abs(puntajes["PC2"]).max())
    for var, fila in cargas.iterrows():
        x, y = fila["PC1"] * escala, fila["PC2"] * escala
        ax.annotate("", xy=(x, y), xytext=(0, 0), arrowprops={"arrowstyle": "->", "color": TINTA, "lw": 1.1})
        ax.text(x * 1.07, y * 1.07, etiquetas.get(var, var), fontsize=8, color=TINTA, ha="center", va="center")
    ax.axhline(0, color=GRIS, lw=0.6)
    ax.axvline(0, color=GRIS, lw=0.6)
    ax.set_xlabel(f"PC1 ({100 * varianza[0]:.1f} % de la varianza)")
    ax.set_ylabel(f"PC2 ({100 * varianza[1]:.1f} % de la varianza)")
    ax.set_title("Biplot: centros de playa en PC1-PC2 (puntos: centro-año; flechas: variables)", fontsize=11, pad=12)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    _guardar(fig, ruta)


def mapa_correlaciones(corr: pd.DataFrame, etiquetas: dict, ruta: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.6, 5.6))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    nombres = [etiquetas.get(c, c) for c in corr.columns]
    ax.set_xticks(range(len(nombres)), nombres, rotation=40, ha="right", fontsize=8)
    ax.set_yticks(range(len(nombres)), nombres, fontsize=8)
    for i in range(len(nombres)):
        for j in range(len(nombres)):
            ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center", fontsize=7.5, color=TINTA if abs(corr.values[i, j]) < 0.6 else "white")
    fig.colorbar(im, ax=ax, shrink=0.8, label="Correlación de Pearson")
    ax.set_title("Matriz de correlaciones (171 centro-año)", fontsize=11)
    _guardar(fig, ruta)
