import os
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.lines as mlines
import matplotlib.patheffects as pe
import warnings

warnings.filterwarnings("ignore")

# Resolve all relative paths from the repository root, regardless of CWD
import os as _os
from pathlib import Path as _Path
_os.chdir(_Path(__file__).resolve().parent.parent)

# ── 1. CAMINHOS DOS ARQUIVOS (Ajuste se estiverem em subpastas) ───────────
SHP_FUNDO = "data/shapefiles/BR_Pais_2025/BR_Pais_2025.shp"
SHP_ESTADOS = "data/shapefiles/BR_UF_2025/BR_UF_2025.shp"
SHP_MACRO = "data/shapefiles/macro_RH/macro_RH.shp"
SHP_MESO  = "data/shapefiles/meso_RH/meso_RH.shp"
SHP_MICRO = "data/shapefiles/micro_RH/micro_RH.shp"
SHP_DNAEE = "data/shapefiles/SNIRH_BaciasDNAEE/SNIRH_SUbBaciasDNAEE.shp" 
OUT_DIR   = "figures"
os.makedirs(OUT_DIR, exist_ok=True)

def main():
    print("Loading shapefiles...")
    try:
        gdf_macro = gpd.read_file(SHP_MACRO)
        gdf_meso  = gpd.read_file(SHP_MESO)
        gdf_micro = gpd.read_file(SHP_MICRO)
        gdf_dnaee = gpd.read_file(SHP_DNAEE)

        # ── CRS ALIGNMENT ────────
        crs_padrao = gdf_macro.crs
        print("Aligning coordinate systems...")

        gdf_meso  = gdf_meso.to_crs(crs_padrao)
        gdf_micro = gdf_micro.to_crs(crs_padrao)
        gdf_dnaee = gdf_dnaee.to_crs(crs_padrao)

    except Exception as e:
        print(f"Error reading shapefiles: {e}")
        return

    # ── 2. BASIN SELECTION ──────────────────────────────
    print("Filtering and categorizing basins...")
    
    # MACRO
    alvos_macro = ['SÃO FRANCISCO', 'TOCANTINS-ARAGUAIA', 'PARAGUAI']
    destaque_macro = gdf_macro[gdf_macro['nm_macroRH'].isin(alvos_macro)][['nm_macroRH', 'geometry']]
    destaque_macro.rename(columns={'nm_macroRH': 'NOME'}, inplace=True)
    destaque_macro['NOME'] = destaque_macro['NOME'].str.title()

    # MESO
    alvos_meso = ['Piancó-Piranhas-Açu', 'Doce', 'Paraíba do Sul', 'Paranaíba', 'Paranapanema', 'Grande']
    destaque_meso = gdf_meso[gdf_meso['nm_mesoRH'].isin(alvos_meso)][['nm_mesoRH', 'geometry']]
    destaque_meso.rename(columns={'nm_mesoRH': 'NOME'}, inplace=True)

    # MICRO
    alvos_micro = ['PCJ', 'Alto Tietê', 'Itajaí', 'Verde Grande']
    destaque_micro = gdf_micro[gdf_micro['nm_microRH'].isin(alvos_micro)][['nm_microRH', 'geometry']]
    destaque_micro.rename(columns={'nm_microRH': 'NOME'}, inplace=True)

    # MARGEM DIREITA AMAZONAS
    alvos_mda_meso = ['Xingu', 'Tapajós', 'Madeira', 'Purus', 'Javari/Juruá']
    mda_meso = gdf_meso[gdf_meso['nm_mesoRH'].isin(alvos_mda_meso)][['geometry']]
    alvos_mda_micro = ['Jutaí']
    mda_micro = gdf_micro[gdf_micro['nm_microRH'].isin(alvos_mda_micro)][['geometry']]
    
    destaque_dnaee = pd.concat([mda_meso, mda_micro])
    destaque_dnaee['NOME'] = 'Margem Direita Amazonas'

    # ── 3. MERGE, DISSOLVE AND SORT BY SIZE ─────────────────────────────
    bacias_final = pd.concat([destaque_macro, destaque_meso, destaque_micro, destaque_dnaee])
    bacias_final = bacias_final.dissolve(by='NOME').reset_index()

    # Temporarily project to SIRGAS 2000 Polyconic (EPSG:5880) to calculate area in km²
    print("Calculating areas for sorting...")
    bacias_final['area_km2'] = bacias_final.to_crs(epsg=5880).area / 1e6

    # Sort from largest to smallest
    bacias_final = bacias_final.sort_values(by='area_km2', ascending=False).reset_index(drop=True)

    # Create ID column starting from 1
    bacias_final['ID'] = bacias_final.index + 1

    # ── 4. MAP PLOTTING (Sandwich Technique) ─────────────────────────────
    print("Drawing the map...")
    plt.rcParams['font.family'] = ['Palatino Linotype', 'Palatino', 'Book Antiqua', 'serif']
    fig, ax = plt.subplots(figsize=(14, 12), layout="compressed")
    fig.patch.set_facecolor("white")

    # Layer 1: Country outline (background)
    try:
        gdf_fundo = gpd.read_file(SHP_FUNDO).to_crs(crs_padrao)
        gdf_fundo.plot(ax=ax, color="#F8F8F8", edgecolor="#727374", zorder=1)
    except Exception as e:
        print(f"Warning: Could not load the Brazil map. ({e})")

    COR_UNICA_BACIAS = "#B8C6D1"

    # Layer 2: BASINS fill only, no borders
    bacias_final.plot(
        ax=ax,
        color=COR_UNICA_BACIAS,
        edgecolor="none",
        alpha=0.8,
        zorder=2
    )

    # Layer 3: STATE borders overlaid on top of the fill
    try:
        gdf_estados = gpd.read_file(SHP_ESTADOS).to_crs(crs_padrao)
        gdf_estados.plot(
            ax=ax,
            facecolor="none",
            edgecolor="#929090",
            linewidth=0.4,
            alpha=0.7,
            zorder=3
        )
    except Exception as e:
        print(f"Warning: Could not load the States for the background. ({e})")

    # Layer 4: BASIN BORDERS drawn last to cover overlaps
    bacias_final.plot(
        ax=ax,
        facecolor="none",
        edgecolor="#000000",
        linewidth=0.7,
        zorder=4
    )

    # Layer 5: NUMBERS AT THE CENTER OF EACH BASIN
    # Manual offsets (dx, dy) in CRS units for labels that need nudging
    label_offsets = {
        'Grande':     (-0.2, -0.5),
        'Alto Tietê': ( 0.0, -0.2),
        'PCJ':        ( 0.0, -0.2),
        'Paranaíba':  ( 0.5,  0.0),
        'Paraguai':   (-0.5,  0.0),
    }

    for idx, row in bacias_final.iterrows():
        ponto = row.geometry.representative_point()
        dx, dy = label_offsets.get(row['NOME'], (0, 0))

        ax.text(
            ponto.x + dx, ponto.y + dy, str(row['ID']),
            fontsize=12,
            fontweight='bold',
            color='black',
            ha='center', va='center',
            zorder=5,
            path_effects=[pe.withStroke(linewidth=3, foreground="white")]
        )

    # ── 5. LEGEND ──────────────────────────────────────────────────────────
    ax.axis("off")

    legend_elements = []

    # Build legend using text only (no color boxes)
    for idx, row in bacias_final.iterrows():
        rotulo = f"{row['ID']} - {row['NOME']}"
        legend_elements.append(
            mlines.Line2D([], [], linestyle='none', label=rotulo)
        )

    # Add state boundary line at the end
    legend_elements.append(
        mlines.Line2D([], [], color='#929090', linewidth=1.5, label='State Boundaries')
    )

    # Insert legend in the lower-left corner (2 columns)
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

    # ── 6. AREA SUMMARY (Terminal) ──────────────────────────────────────────
    gdf_fundo_sirgas = gdf_fundo.to_crs(epsg=5880)
    area_total_br = gdf_fundo_sirgas.geometry.area.sum() / 1e6

    area_analisada = bacias_final['area_km2'].sum()

    percentual = (area_analisada / area_total_br) * 100

    def format_br(valor):
        return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    print("\n" + "="*60)
    print("📊 TERRITORIAL SUMMARY - RIVER BASINS")
    print("="*60)
    print(f"Total Territorial Area (Brazil): {format_br(area_total_br)} km²")
    print(f"Total Analyzed Area (Basins):    {format_br(area_analisada)} km²")
    print(f"Share of National Territory:     {percentual:.2f}%")
    print("="*60 + "\n")

    out_path = os.path.join(OUT_DIR, "Figura_3_Bacias_Brasil_Numerada.png")
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    print(f"✅ Final map saved successfully to: {out_path}")

if __name__ == "__main__":
    main()