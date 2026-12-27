import os
import glob
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure outputs/figures directory exists
os.makedirs('outputs/figures', exist_ok=True)

# Remove top10_pareto.png if it exists
pareto_path = 'outputs/figures/top10_pareto.png'
if os.path.exists(pareto_path):
    os.remove(pareto_path)

# 1. Read CSV from data/raw/ocupabilidad_hotelera_mincetur*.csv
csv_files = glob.glob('data/raw/ocupabilidad_hotelera_mincetur*.csv')
if not csv_files:
    raise FileNotFoundError("No se encontró el archivo CSV en data/raw/ocupabilidad_hotelera_mincetur*.csv")

csv_path = csv_files[0]
print(f"Leyendo {csv_path}...")
df = pd.read_csv(csv_path, encoding='utf-8-sig')

# 2. Normalize column names to lowercase
df.columns = [c.replace('\ufeff', '').strip().lower() for c in df.columns]
print("Columnas normalizadas:", df.columns.tolist())

# 3. Preventive deduplication by grain (año, mes, ubigeo, región, id_clase, id_categoria if exist)
potential_grain = []
for c in df.columns:
    c_lower = c.lower()
    if (any(x in c_lower for x in ['ao', 'año', 'ano']) or
        c_lower == 'mes' or
        'ubigeo' in c_lower or
        any(x in c_lower for x in ['regi', 'región', 'regin']) or
        'id_clase' in c_lower or
        'id_categoria' in c_lower):
        potential_grain.append(c)
grain_cols = list(dict.fromkeys(potential_grain))
print(f"Grano para deduplicación preventiva: {grain_cols}")

if grain_cols:
    initial_len = len(df)
    df = df.drop_duplicates(subset=grain_cols, keep='last')
    print(f"Deduplicación preventiva: {initial_len} -> {len(df)} filas (eliminadas {initial_len - len(df)} duplicadas)")

# Ensure numeric columns are numeric
numeric_cols = [
    'arribos_total', 'arribos_nacional', 'arribos_extranjero',
    'pernoctaciones_total', 'pernoctaciones_nacional', 'pernoctaciones_extranjero',
    'permanencia_total', 'permanencia_nacional', 'permanencia_extranjero',
    'número_establecimientos', 'número_habitaciones', 'número_plazas_cama', 'total_empleo'
]
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# 4. Resumen departamental EDA
region_col = next((c for c in df.columns if 'regi' in c), df.columns[2])

dept_sum = df.groupby(region_col)[[
    'arribos_total', 'arribos_nacional', 'arribos_extranjero',
    'pernoctaciones_total', 'pernoctaciones_nacional', 'pernoctaciones_extranjero'
]].sum().reset_index()

dept_cap = df.groupby(region_col)[[
    'número_establecimientos', 'número_habitaciones', 'número_plazas_cama', 'total_empleo'
]].mean().reset_index()

df_dept = pd.merge(dept_sum, dept_cap, on=region_col, how='left')

df_dept['permanencia_total'] = np.where(
    df_dept['arribos_total'] > 0,
    df_dept['pernoctaciones_total'] / df_dept['arribos_total'],
    0
)
if 'pernoctaciones_nacional' in df_dept.columns and 'arribos_nacional' in df_dept.columns:
    df_dept['permanencia_nacional'] = np.where(
        df_dept['arribos_nacional'] > 0,
        df_dept['pernoctaciones_nacional'] / df_dept['arribos_nacional'],
        0
    )
if 'pernoctaciones_extranjero' in df_dept.columns and 'arribos_extranjero' in df_dept.columns:
    df_dept['permanencia_extranjero'] = np.where(
        df_dept['arribos_extranjero'] > 0,
        df_dept['pernoctaciones_extranjero'] / df_dept['arribos_extranjero'],
        0
    )

resumen_csv_path = 'outputs/figures/resumen_departamental_eda.csv'
df_dept.to_csv(resumen_csv_path, index=False, encoding='utf-8')
print(f"Guardado resumen departamental en {resumen_csv_path}")

# Set plotting style (coherent blue palette with Blues, 300 dpi)
sns.set_theme(style='whitegrid')

# --- 1. nacional_vs_extranjero.png ---
if 'pernoctaciones_nacional' in df_dept.columns and 'pernoctaciones_extranjero' in df_dept.columns:
    plt.figure(figsize=(12, 6), dpi=300)
    top_nat_ext = df_dept.sort_values(by='pernoctaciones_total', ascending=False).head(10)

    x = np.arange(len(top_nat_ext))
    width = 0.35

    plt.bar(x - width/2, top_nat_ext['pernoctaciones_nacional'] / 1e6, width, label='Nacional', color='#6baed6')
    plt.bar(x + width/2, top_nat_ext['pernoctaciones_extranjero'] / 1e6, width, label='Extranjero', color='#08306b')

    plt.xlabel('Región / Departamento', fontsize=12, fontweight='bold')
    plt.ylabel('Pernoctaciones (Millones)', fontsize=12, fontweight='bold')
    plt.title('Pernoctaciones: Nacional vs Extranjero (Top 10 Departamentos)', fontsize=14, fontweight='bold', pad=15)
    plt.xticks(x, top_nat_ext[region_col], rotation=45, ha='right')
    plt.legend()
    plt.tight_layout()
    plt.savefig('outputs/figures/nacional_vs_extranjero.png', dpi=300)
    plt.close()
    print("Generado nacional_vs_extranjero.png")

# --- 2. heatmap_estacionalidad.png ---
year_col = next((c for c in df.columns if any(x in c for x in ['ao', 'año', 'ano'])), None)
month_col = next((c for c in df.columns if c == 'mes'), None)
if year_col and month_col:
    plt.figure(figsize=(10, 6), dpi=300)
    pivot_est = df.groupby([year_col, month_col])['pernoctaciones_total'].sum().unstack() / 1e3
    ax = sns.heatmap(pivot_est, cmap="Blues", annot=True, fmt=".0f", cbar_kws={'label': 'Pernoctaciones (Miles)'})
    plt.title('Mapa de Calor: Estacionalidad de Pernoctaciones (Año × Mes)', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Mes', fontsize=12, fontweight='bold')
    plt.ylabel('Año', fontsize=12, fontweight='bold')
    
    # Note footnote about 2025 up to month 6
    plt.figtext(0.12, 0.01, "*Nota: Los datos del año 2025 comprenden únicamente hasta el mes de junio (mes 6).", fontsize=9, fontstyle='italic', color='dimgray')
    
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig('outputs/figures/heatmap_estacionalidad.png', dpi=300)
    plt.close()
    print("Generado heatmap_estacionalidad.png")

# --- 3. oferta_vs_demanda.png ---
oferta_col = 'número_habitaciones' if 'número_habitaciones' in df_dept.columns else ('número_plazas_cama' if 'número_plazas_cama' in df_dept.columns else None)
if oferta_col and 'pernoctaciones_total' in df_dept.columns:
    plt.figure(figsize=(10, 6), dpi=300)
    
    # Filter out zero or negative values for log scale
    df_plot = df_dept[(df_dept[oferta_col] > 0) & (df_dept['pernoctaciones_total'] > 0)].copy()
    
    x = df_plot[oferta_col]
    y = df_plot['pernoctaciones_total']
    
    plt.scatter(x, y, color='#2171b5', s=80, alpha=0.8, edgecolors='k', linewidths=0.5, label='Departamentos')
    
    # Log-log scale
    plt.xscale('log')
    plt.yscale('log')
    
    # Clean trend line in log-log space (no shaded error band dropping below 0)
    log_x = np.log10(x)
    log_y = np.log10(y)
    poly = np.polyfit(log_x, log_y, 1)
    x_line = np.logspace(np.log10(x.min()), np.log10(x.max()), 100)
    y_line = 10**(poly[1]) * (x_line**poly[0])
    plt.plot(x_line, y_line, color='#08306b', linestyle='--', linewidth=2, label='Tendencia Log-Log')
    
    # Label key/outlier departments (e.g. Lima, Cusco, Arequipa, Ica, La Libertad, Piura, etc.)
    key_depts = ['lima', 'cusco', 'arequipa', 'ica', 'la libertad', 'piura', 'puno', 'junín', 'lambayeque', 'loreto', 'tacna']
    for idx, row in df_plot.iterrows():
        dept_name = str(row[region_col])
        if any(k in dept_name.lower() for k in key_depts):
            plt.annotate(
                dept_name.title(),
                (row[oferta_col], row['pernoctaciones_total']),
                xytext=(5, 5), textcoords='offset points',
                fontsize=9, fontweight='bold', color='#041e42'
            )
            
    plt.xlabel('Oferta Hotelera Promedio (' + oferta_col.replace('_', ' ').title() + ') [Escala Log]', fontsize=12, fontweight='bold')
    plt.ylabel('Demanda - Pernoctaciones Totales [Escala Log]', fontsize=12, fontweight='bold')
    plt.title('Relación Oferta vs Demanda Hotelera por Departamento (Log-Log)', fontsize=14, fontweight='bold', pad=15)
    plt.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig('outputs/figures/oferta_vs_demanda.png', dpi=300)
    plt.close()
    print("Generado oferta_vs_demanda.png")

print("¡Análisis EDA y gráficos actualizados exitosamente!")
