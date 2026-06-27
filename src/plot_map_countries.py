import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import matplotlib.patheffects as pe
import warnings

warnings.filterwarnings("ignore")

# Resolve all relative paths from the repository root, regardless of CWD
import os as _os
from pathlib import Path as _Path
_os.chdir(_Path(__file__).resolve().parent.parent)

def main():
    print("Loading the world map...")
    try:
        caminho_shp = "data/shapefiles/ne_50m_admin_0_countries/ne_50m_admin_0_countries.shp"
        mundo = gpd.read_file(caminho_shp)
    except Exception as e:
        print(f"Error loading the map: {e}")
        return

    # ── 1. COUNTRY SELECTION ───────────────────────────────────────────────
    print("Filtering target countries...")
    
    # Lista de países analisados (em INGLÊS)
    paises_alvo = [
        'Brazil', 'South Africa', 'Australia',
        'France', 'Spain', 'United States of America',
        'Portugal', 'Mexico', 'Ireland', 
        'Chad', 'Cameroon', 'Central African Republic',
        'Niger', 'Nigeria', 'China', 'India'
    ]

    # Filtra mantendo apenas os países da lista
    destaque = mundo[mundo['SOVEREIGNT'].isin(paises_alvo)].copy()

    if destaque.empty:
        print("⚠️ No countries found. Check the spelling in English.")
        return

    # Merge all territories of the same country (e.g. French Guiana with France)
    destaque = destaque.dissolve(by='SOVEREIGNT').reset_index()

    # ── 2. SORT BY AREA ───────────────────────────────────────────────
    print("Calculating areas for sorting...")
    # Project to EPSG:6933 (Equal Area Cylindrical) for accurate global areas
    destaque['area_km2'] = destaque.to_crs(epsg=6933).area / 1e6

    # Sort from largest to smallest
    destaque = destaque.sort_values(by='area_km2', ascending=False).reset_index(drop=True)

    # Create ID column starting from 1
    destaque['ID'] = destaque.index + 1

    # ── 3. MAP PLOTTING (Sandwich Technique) ─────────────────────────
    print("Drawing the map...")
    plt.rcParams['font.family'] = ['Palatino Linotype', 'Palatino', 'Book Antiqua', 'serif']
    fig, ax = plt.subplots(figsize=(16, 10), layout="compressed")
    fig.patch.set_facecolor("white")

    COR_UNICA = "#B8C6D1"  # Steel blue

    # Layer 1: ALL COUNTRIES (global background in very light gray)
    mundo.plot(
        ax=ax,
        color="#F8F8F8",
        edgecolor="#D0D0D0",
        linewidth=0.5,
        zorder=1
    )

    # Layer 2: TARGET COUNTRIES fill only, no borders
    destaque.plot(
        ax=ax,
        color=COR_UNICA,
        edgecolor="none",
        alpha=0.9,
        zorder=2
    )

    # Layer 3: TARGET COUNTRY BORDERS
    destaque.plot(
        ax=ax,
        facecolor="none",
        edgecolor="#000000",
        linewidth=0.8,
        zorder=3
    )

    # Layer 4: NUMBERS AT THE CENTER OF EACH COUNTRY
    for idx, row in destaque.iterrows():
        ponto = row.geometry.representative_point()
        
        ax.text(
            ponto.x, ponto.y, str(row['ID']), 
            fontsize=10, 
            fontweight='bold', 
            color='black',
            ha='center', va='center', 
            zorder=4,
            path_effects=[pe.withStroke(linewidth=3, foreground="white")]
        )

    # ── 4. LEGEND ──────────────────────────────────────────────────────────
    ax.axis("off")

    legend_elements = []

    # Build legend using text only (ID - Name)
    for idx, row in destaque.iterrows():
        rotulo = f"{row['ID']} - {row['SOVEREIGNT']}"
        legend_elements.append(
            mlines.Line2D([], [], linestyle='none', label=rotulo)
        )

    # Insert legend in the lower-left corner
    ax.legend(
        handles=legend_elements,
        loc='lower left',
        fontsize=12,
        ncol=2,
        framealpha=0.95,
        title="Legend (Sorted by Area)",
        title_fontproperties={'weight': 'bold'},
        handletextpad=0.2
    )

    out_path = "figures/Mapa_Mundi_Paises_Analisados.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    print(f"✅ Map saved successfully to: {out_path}")

if __name__ == "__main__":
    main()