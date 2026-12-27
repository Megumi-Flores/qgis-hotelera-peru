import os

# 1. Configurar entorno QGIS / Proj / Gdal ANTES de importar geopandas
os.environ['PROJ_DATA'] = r'C:\Program Files\QGIS 3.44.16\share\proj'
os.environ['GDAL_DATA'] = r'C:\Program Files\QGIS 3.44.16\share\gdal'

import pandas as pd
import geopandas as gpd

# Rutas
csv_raw_path = 'data/raw/ocupabilidad_hotelera_mincetur_consolidado_corregido.csv'
interim_dir = 'data/interim'
outputs_dir = 'outputs'
csv_interim_path = os.path.join(interim_dir, 'mincetur_regional.csv')
shp_path = 'data/raw/LIMITE_DEPARTAMENTAL_INEI_geogpsperu.shp'
gpkg_path = os.path.join(outputs_dir, 'hospedajes_peru.gpkg')

os.makedirs(interim_dir, exist_ok=True)
os.makedirs(outputs_dir, exist_ok=True)

# 2. Leer CSV con encoding='utf-8-sig'
print(f'Leyendo {csv_raw_path}...')
df = pd.read_csv(csv_raw_path, encoding='utf-8-sig')

print('Columnas encontradas en CSV:', list(df.columns))

# Normalizar ubigeo y extraer cod_dep
df['ubigeo_str'] = df['ubigeo'].astype(str).str.zfill(6)
df['cod_dep'] = df['ubigeo_str'].str[:2]

# 3. Agregación por cod_dep
sum_cols = [
    'arribos_total', 'arribos_nacional', 'arribos_extranjero',
    'pernoctaciones_total', 'pernoctaciones_nacional', 'pernoctaciones_extranjero',
    'número_establecimientos', 'número_habitaciones', 'número_plazas_cama',
    'total_empleo'
]
mean_cols = [
    'permanencia_total', 'permanencia_nacional', 'permanencia_extranjero',
    'porcentaje_tnoh', 'porcentaje_tnoc'
]

agg_dict = {col: 'sum' for col in sum_cols}
agg_dict.update({col: 'mean' for col in mean_cols})
agg_dict['región'] = 'first'

df_regional = df.groupby('cod_dep').agg(agg_dict).reset_index()

print(f'Filas en mincetur_regional: {len(df_regional)}')

# 4. Guardar tabla agregada en CSV (UTF-8)
df_regional.to_csv(csv_interim_path, index=False, encoding='utf-8')
print(f'Guardado en {csv_interim_path}')

# 5. Leer Shapefile, conservar solo CCDD, DEPARTAMEN, geometry
print(f'Leyendo shapefile {shp_path}...')
gdf = gpd.read_file(shp_path)
cols_to_keep = ['CCDD', 'DEPARTAMEN', 'geometry']
gdf = gdf[[c for c in cols_to_keep if c in gdf.columns]]

# Unir con mincetur_regional por CCDD == cod_dep
gdf_merged = gdf.merge(df_regional, left_on='CCDD', right_on='cod_dep', how='left')

# 6. Exportar a GPKG
gdf_merged.to_file(gpkg_path, driver='GPKG', layer='hospedajes_departamental')
print(f'Exportado a {gpkg_path}')

# Resumen final
print('\n--- RESUMEN DE AUDITORÍA ---')
print(f'Filas en mincetur_regional.csv: {len(df_regional)}')
nulls_cod_dep = df_regional['cod_dep'].isnull().sum()
nulls_ccdd = gdf_merged['CCDD'].isnull().sum()
print(f'Nulos en cod_dep (CSV): {nulls_cod_dep}')
print(f'Nulos en CCDD (Shapefile): {nulls_ccdd}')
match_exact = (gdf_merged['cod_dep'].notnull().all()) and (len(gdf_merged) == len(df_regional)) and (len(gdf_merged) == len(gdf))
print(f'¿Match exacto para los 25 departamentos?: {match_exact}')
print('Departamentos en shp vs cod_dep en CSV:')
print(gdf_merged[['CCDD', 'DEPARTAMEN', 'cod_dep', 'región']].to_string())
