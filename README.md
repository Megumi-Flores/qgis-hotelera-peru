# QGIS-Hotelera: Análisis Espacial y Estadístico de Ocupabilidad Hotelera en el Perú

Proyecto de Ciencia de Datos y Sistemas de Información Geográfica (SIG) enfocado en el análisis exploratorio de datos (EDA) y cartografía temática de la ocupabilidad hotelera e infraestructura de hospedaje en el Perú, utilizando datos oficiales de MINCETUR y límites departamentales del INEI.

---

## Estructura del Repositorio

```text
QGIS-Hotelera/
│
├── mapa_hospedajes.qgz            # Proyecto principal de QGIS (en raíz)
├── README.md                      # Documentación del proyecto
├── .gitignore                     # Archivos excluidos del control de versiones
│
├── scripts/
│   ├── preparar_mincetur.py       # Script de preparación, limpieza y uniones espaciales
│   └── graficos_eda.py            # Script de análisis exploratorio (EDA) y generación de gráficos
│
├── data/
│   ├── raw/                       # Datos crudos (CSV MINCETUR y Shapefiles INEI - Inmutables)
│   └── interim/
│       ├── mincetur_regional.csv  # Tabla agregada regional intermedia
│       └── hospedajes_peru.gpkg   # Capa espacial GeoPackage departamental
│
├── outputs/
│   ├── mapa_pernoctaciones.png    # Mapa temático exportado (PNG, 300 DPI)
│   ├── mapa_pernoctaciones.pdf    # Mapa temático exportado (PDF vectorial)
│   └── figures/
│       ├── nacional_vs_extranjero.png # Comparativa de pernoctaciones nacionales vs extranjeros
│       ├── heatmap_estacionalidad.png # Mapa de calor estacional (Año × Mes, incluye nota 2025 hasta mes 6)
│       ├── oferta_vs_demanda.png  # Relación oferta vs demanda en escala log-log (evitando sesgo de Lima)
│       └── resumen_departamental_eda.csv # Resumen estadístico departamental EDA
│
└── Memoria / Informe (Word)       # Documento de memoria técnica y reporte analítico
```

---

## Requisitos e Instalación

Asegúrese de tener instalado Python (3.8+) junto con las librerías necesarias para análisis de datos y geoprocesamiento (`pandas`, `numpy`, `geopandas`, `matplotlib`, `seaborn`).

```bash
pip install pandas numpy geopandas matplotlib seaborn
```

---

## Ejecución de Scripts

1. **Preparación y unión geoespacial:**
   ```bash
   python scripts/preparar_mincetur.py
   ```
   *Procesa el consolidado de ocupabilidad hotelera, realiza agregaciones por departamento y genera el GeoPackage en `data/interim/hospedajes_peru.gpkg`.*

2. **Generación de Gráficos EDA y Resumen Estadístico:**
   ```bash
   python scripts/graficos_eda.py
   ```
   *Normaliza columnas, realiza deduplicación preventiva por grano, calcula la permanencia ponderada por arribos y exporta los gráficos a 300 DPI con paleta temática `Blues` (incluyendo escala log-log para oferta vs demanda y nota temporal en estacionalidad) junto con la tabla resumen en `outputs/figures/resumen_departamental_eda.csv`.*

---

## Proyecto QGIS

El archivo `mapa_hospedajes.qgz` en la raíz del proyecto integra la capa espacial `hospedajes_peru.gpkg` con los datos estadísticos de MINCETUR para la representación cartográfica de pernoctaciones y flujos turísticos a nivel nacional.
