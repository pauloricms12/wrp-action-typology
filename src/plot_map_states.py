import os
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

# ── 1. CAMINHOS DOS ARQUIVOS (Ajuste se necessário) ───────────
SHP_FUNDO = "data/shapefiles/BR_Pais_2025/BR_Pais_2025.shp"
SHP_ESTADOS = "data/shapefiles/BR_UF_2025/BR_UF_2025.shp"
OUT_DIR   = "figures"
os.makedirs(OUT_DIR, exist_ok=True)

def main():
    print("Loading shapefiles...")
    try:
        gdf_fundo = gpd.read_file(SHP_FUNDO)
        gdf_estados = gpd.read_file(SHP_ESTADOS)

        # ── CRS ALIGNMENT ────────
        crs_padrao = gdf_fundo.crs
        print("Aligning coordinate systems...")
        gdf_estados = gdf_estados.to_crs(crs_padrao)

    except Exception as e:
        print(f"Error reading shapefiles: {e}")
        return

    # ── 2. STATE SELECTION ──────────────────────────────
    print("Filtering analyzed states...")
    
    estados_alvo = [
        'Acre', 'Alagoas', 'Amapá', 'Amazonas', 'Espírito Santo', 
        'Maranhão', 'Mato Grosso', 'Mato Grosso do Sul', 'Minas Gerais', 
        'Paraná', 'Paraíba', 'Pará', 'Pernambuco', 'Rio Grande do Norte', 
        'Rio Grande do Sul', 'Rio de Janeiro', 'Rondônia', 'Santa Catarina', 
        'São Paulo', 'Tocantins'
    ]
    
    # IBGE state name column is usually 'NM_UF' or 'NM_ESTADO'
    col_nome = 'NM_UF' if 'NM_UF' in gdf_estados.columns else 'NM_ESTADO'

    # Filter keeping only target states
    destaque_estados = gdf_estados[gdf_estados[col_nome].isin(estados_alvo)].copy()
    destaque_estados.rename(columns={col_nome: 'NOME'}, inplace=True)

    # ── 3. SORT BY SIZE AND NUMBER ─────────────────────────────
    print("Calculating areas for sorting...")
    # Temporarily project to SIRGAS 2000 Polyconic (EPSG:5880) to calculate area
    destaque_estados['area_km2'] = destaque_estados.to_crs(epsg=5880).area / 1e6

    # Sort from largest (Amazonas) to smallest
    destaque_estados = destaque_estados.sort_values(by='area_km2', ascending=False).reset_index(drop=True)

    # Create ID column starting from 1
    destaque_estados['ID'] = destaque_estados.index + 1

    # ── 4. MAP PLOTTING (Sandwich Technique) ─────────────────────────────
    print("Drawing the map...")
    plt.rcParams['font.family'] = ['Palatino Linotype', 'Palatino', 'Book Antiqua', 'serif']
    fig, ax = plt.subplots(figsize=(14, 12), layout="compressed")
    fig.patch.set_facecolor("white")

    COR_UNICA = "#B8C6D1"  # Soft steel blue

    # Layer 1: Country outline (background)
    gdf_fundo.plot(ax=ax, color="#F8F8F8", edgecolor="#727374", zorder=1)

    # Layer 2: STATE fill only, no borders
    destaque_estados.plot(
        ax=ax,
        color=COR_UNICA,
        edgecolor="none",
        alpha=0.8,
        zorder=2
    )

    # Layer 3: ALL STATES borders overlaid on top of the fill
    gdf_estados.plot(
        ax=ax,
        facecolor="none",
        edgecolor="#929090",
        linewidth=0.4,
        alpha=0.7,
        zorder=3
    )

    # Layer 4: HIGHLIGHTED STATE BORDERS drawn last
    destaque_estados.plot(
        ax=ax,
        facecolor="none",
        edgecolor="#000000",
        linewidth=0.8,
        zorder=4
    )

    # Layer 5: NUMBERS AT THE CENTER OF EACH STATE
    for idx, row in destaque_estados.iterrows():
        ponto = row.geometry.representative_point()
        
        ax.text(
            ponto.x, ponto.y, str(row['ID']), 
            fontsize=11, 
            fontweight='bold', 
            color='black',
            ha='center', va='center', 
            zorder=5,
            path_effects=[pe.withStroke(linewidth=3, foreground="white")]
        )

    # ── 5. LEGEND ──────────────────────────────────────────────────────────
    ax.axis("off")

    legend_elements = []

    # Build legend using text only
    for idx, row in destaque_estados.iterrows():
        rotulo = f"{row['ID']} - {row['NOME']}"
        legend_elements.append(
            mlines.Line2D([], [], linestyle='none', label=rotulo)
        )

    # Insert legend in the lower-left corner (3 columns to fit all 20 states)
    ax.legend(
        handles=legend_elements,
        loc='lower left',
        fontsize=13,
        ncol=1,
        framealpha=0.95,
        title="Legend (Sorted by Area)",
        title_fontproperties={'weight': 'bold'},
        handletextpad=0.2
    )

    out_path = os.path.join(OUT_DIR, "Figura_Estados_Analisados.png")
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    print(f"✅ Map saved successfully to: {out_path}")

    # ── 6. AREA SUMMARY (Terminal) ──────────────────────────────────────────
    gdf_fundo_sirgas = gdf_fundo.to_crs(epsg=5880)
    area_total_br = gdf_fundo_sirgas.geometry.area.sum() / 1e6

    area_analisada = destaque_estados['area_km2'].sum()

    percentual = (area_analisada / area_total_br) * 100

    def format_br(valor):
        return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    print("\n" + "="*60)
    print("📊 TERRITORIAL SUMMARY - ANALYZED STATES")
    print("="*60)
    print(f"Total Territorial Area (Brazil): {format_br(area_total_br)} km²")
    print(f"Total Analyzed Area (States):    {format_br(area_analisada)} km²")
    print(f"Share of National Territory:     {percentual:.2f}%")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()