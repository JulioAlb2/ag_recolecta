# Capa satelital — Matriz de costos

La capa satelital mejora la **matriz N×N de costos** del motor AG Recolecta estimando, para cada par de nodos (depósito + puntos de recolección), una distancia más realista que el Haversine plano y un perfil de terreno (pendiente + tipo de suelo) que alimenta el modelo multi-objetivo de combustible y llantas.

Está pensada para el contexto de **Suchiapa, Chiapas** y zonas aledañas (`las_palmas`, `pacu`), con soporte opcional de rasters GeoTIFF (SRTM y land cover) y un modo de estimación sin archivos externos para desarrollo y pruebas.

---

## Posición en la cascada de costos

`ConstructorMatriz` resuelve cada arista `(origen → destino)` siguiendo esta prioridad:

```
GPS aprendido  >  Satélite (SRTM + land cover)  >  Euclidiano (fallback secundario)
```

| Prioridad | Fuente (`FuenteCosto`) | Cuándo se usa |
|-----------|------------------------|---------------|
| 1 | `gps` | Hay suficientes tracks GPS históricos entre el par de nodos |
| 2 | `satellite` | El analizador satelital está disponible y el cálculo no falla |
| 3 | `euclidean` | Sin GPS ni satélite (o error en el pipeline satelital) |

El euclidiano **ya no es el método principal**: solo actúa como respaldo cuando la capa satelital está desactivada o no puede calcular el tramo.

```mermaid
flowchart TD
    A[Par origen-destino] --> B{¿GPS con datos suficientes?}
    B -->|Sí| C[Distancia y tiempo desde tracks]
    C --> D[Enriquecer con pendiente/terreno satelital si hay]
    B -->|No| E{¿Analizador satelital disponible?}
    E -->|Sí| F[Pipeline SRTM + land cover]
    F --> G[CostoArista fuente=satellite]
    E -->|No| H[Haversine + factor zona]
    H --> I[CostoArista fuente=euclidean]
    F -->|Error| H
```

---

## Pipeline satelital (por tramo)

Para cada par de coordenadas, `AnalizadorTramoSatelital` ejecuta:

1. **Muestreo** — Interpola `N` puntos equiespaciados entre origen y destino (incluye extremos).
2. **Elevación** — Consulta altitud en cada muestra (GeoTIFF SRTM o modelo estimado regional).
3. **Land cover** — Clasifica tipo de terreno en cada muestra (raster Esri o heurística por zona).
4. **Pendiente** — Promedia `|Δelevación| / distancia_horizontal` entre muestras consecutivas.
5. **Distancia 3D** — Suma de segmentos `√(horizontal² + Δelev²)` a lo largo del tramo.
6. **Distancia efectiva** — `max(distancia_horizontal_ajustada, distancia_3d)`.
7. **Tipo de terreno del tramo** — Moda de las muestras; en empate, el más restrictivo (mayor costo).

El resultado (`ResultadoTramoSatelital`) se convierte en `CostoArista` con `fuente=FuenteCosto.SATELITE`.

---

## Estructura de módulos

```
services/costos/
├── constructor_matriz_costos.py    # Orquesta la cascada GPS > satélite > euclidiano
└── satellite/
    ├── config_satelite.py          # Configuración y variables de entorno
    ├── muestreo_segmento.py        # Interpolación lineal de coordenadas
    ├── proveedor_elevacion.py      # SRTM raster + DEM estimado Chiapas
    ├── proveedor_cobertura_suelo.py # Land cover raster + estimación por zona
    └── analizador_tramo_satelital.py # Pipeline completo por tramo
```

### `ConfigSatelite`

Dataclass inmutable que centraliza la configuración:

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `srtm_geotiff` | `Path \| None` | Ruta al GeoTIFF de elevación (SRTM u otro DEM) |
| `landcover_geotiff` | `Path \| None` | Ruta al GeoTIFF de cobertura de suelo |
| `muestras_por_segmento` | `int` | Puntos muestreados por tramo (mínimo 2) |
| `usar_estimacion_sin_raster` | `bool` | Si `true`, usa DEM estimado cuando no hay SRTM |

Se construye con `ConfigSatelite.desde_entorno()` leyendo variables de entorno, o se pasa manualmente a `ConstructorMatriz(config_satelite=...)`.

### `ProveedorElevacion`

| Implementación | Requisito | Comportamiento |
|----------------|-----------|----------------|
| `ProveedorElevacionSRTM` | `rasterio` + GeoTIFF válido | Lee elevación en metros por lat/lon |
| `ProveedorElevacionEstimado` | Ninguno | DEM sintético centrado en Suchiapa (~820 m base) con gradiente regional y variación local |

Selección en `crear_proveedor_elevacion()`:

1. Si `SRTM_GEOTIFF_PATH` apunta a un archivo existente → SRTM.
2. Si no, y `usar_estimacion_sin_raster=true` → estimado.
3. Si no → `RuntimeError` (analizador queda con `disponible=false`).

### `ProveedorCoberturaSuelo`

| Implementación | Requisito | Comportamiento |
|----------------|-----------|----------------|
| `ProveedorCoberturaRaster` | `rasterio` + GeoTIFF | Mapea códigos Esri Land Cover → `TipoTerreno` |
| `ProveedorCoberturaPorZona` | Ninguno | Usa `tipo_terreno_por_zona()` y microvariación en zonas rurales |

La zona de referencia para el modo sin raster es la **más restrictiva** entre origen y destino (urbano < rural < bosque < agua).

### Mapeo Esri Land Cover → `TipoTerreno`

Códigos simplificados usados en `proveedor_cobertura_suelo.py`:

| Código Esri | TipoTerreno |
|-------------|-------------|
| 1, 2, 4 | `urbano` |
| 5–10, 13, 15–17 | `rural` |
| 11, 12 | `bosque` |
| 14 | `agua` (arista intratable) |

Códigos no listados se tratan como `rural`.

---

## Variables de entorno

| Variable | Default | Descripción |
|----------|---------|-------------|
| `SRTM_GEOTIFF_PATH` | *(vacío)* | Ruta absoluta o relativa al GeoTIFF SRTM/DEM |
| `LANDCOVER_GEOTIFF_PATH` | *(vacío)* | Ruta al GeoTIFF de cobertura (p. ej. Esri 10 m) |
| `SATELITE_MUESTRAS_SEGMENTO` | `12` | Número de muestras por tramo (mín. 2) |
| `SATELITE_USAR_ESTIMACION` | `true` | `true`/`1`/`yes` habilita DEM estimado sin raster |

### Ejemplo — desarrollo sin rasters

```bash
export SATELITE_USAR_ESTIMACION=true
export SATELITE_MUESTRAS_SEGMENTO=12
python -m uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload
```

### Ejemplo — producción con rasters

```bash
export SRTM_GEOTIFF_PATH=/data/rasters/suchiapa_srtm.tif
export LANDCOVER_GEOTIFF_PATH=/data/rasters/esri_landcover_10m.tif
export SATELITE_MUESTRAS_SEGMENTO=16
export SATELITE_USAR_ESTIMACION=false
```

Con `SATELITE_USAR_ESTIMACION=false` y sin archivos raster válidos, la capa satelital queda **desactivada** y la matriz usa únicamente el fallback euclidiano.

---

## Instalación de dependencias raster

El núcleo del microservicio funciona sin `rasterio`. Para leer GeoTIFF:

```bash
pip install -r requirements.txt
pip install "ag-recolecta[satellite]"
# o directamente:
pip install "rasterio>=1.3,<2.0"
```

En `pyproject.toml` el extra opcional es:

```toml
[project.optional-dependencies]
satellite = ["rasterio>=1.3,<2.0"]
```

---

## Fórmulas de cálculo

### Pendiente promedio

Para cada par de muestras consecutivas `i`, `i+1`:

```
pendiente_i = |elev[i+1] - elev[i]| / distancia_horizontal_i
pendiente_promedio = media(pendiente_i)
```

### Distancia efectiva

```
distancia_horizontal = haversine(origen, destino) × multiplicador_zona(origen, destino)
distancia_3d = Σ √(horizontal_segmento² + Δelevación²)
distancia_efectiva = max(distancia_horizontal, distancia_3d)
```

### Costo de arista (desde `CostoArista.calcular`)

```
combustible = distancia × (1 + pendiente × 0.5) × factor_terreno
llantas     = distancia × (1 + pendiente × 0.3) × factor_terreno
```

Factores de terreno (`domain/constants.py`):

| TipoTerreno | Factor |
|-------------|--------|
| `urbano` | 1.0 |
| `rural` | 1.3 |
| `bosque` | 2.0 |
| `agua` | 999 (arista intratable, `COSTO_INTRATABLE`) |

Multiplicadores de zona (solo en componente horizontal / fallback euclidiano):

| Zona | Factor |
|------|--------|
| `suchiapa` | 1.0 |
| `las_palmas` | 1.4 |
| `pacu` | 1.6 |

---

## Uso programático

### Construir matriz con configuración por defecto (estimación activa)

```python
from services.costos import ConstructorMatriz
from tests.conftest import instancia_demo  # o tu InstanciaVRP

instancia = instancia_demo(4)
matriz = ConstructorMatriz().construir(instancia)

arista = matriz.obtener("DEPOT", "P1")
print(arista.fuente)              # FuenteCosto.SATELITE
print(arista.pendiente_promedio)  # > 0 con estimación
print(arista.distancia_m)
```

### Desactivar satélite (solo euclidiano)

```python
from services.costos import ConstructorMatriz
from services.costos.satellite.config_satelite import ConfigSatelite

config = ConfigSatelite(
    srtm_geotiff=None,
    landcover_geotiff=None,
    muestras_por_segmento=12,
    usar_estimacion_sin_raster=False,
)
matriz = ConstructorMatriz(config_satelite=config).construir(instancia)
```

### Analizar un tramo aislado

```python
from services.costos.satellite.analizador_tramo_satelital import AnalizadorTramoSatelital
from domain.enums import ZonaGeografica

analizador = AnalizadorTramoSatelital()
resultado = analizador.analizar(
    origen=deposito.coordenada,
    destino=punto.coordenada,
    zona_origen=ZonaGeografica.SUCHIAPA,
    zona_destino=ZonaGeografica.LAS_PALMAS,
)

print(resultado.distancia_m, resultado.pendiente_promedio, resultado.tipo_terreno)
print(resultado.distancia_3d_m, resultado.muestras)
```

---

## Comportamiento con GPS aprendido

Cuando existen tracks suficientes para un par, la **distancia y el tiempo** provienen del GPS (`fuente=gps`), pero el analizador satelital puede seguir aportando **pendiente** y **tipo de terreno** si está disponible. Si el satélite falla en ese enriquecimiento, se usa el tipo de terreno inferido solo por zona.

Esto prepara el terreno para calibración futura: distancia real del campo + perfil topográfico satelital.

---

## Tests

```bash
python -m pytest tests/test_capa_satelital.py -v
```

Casos cubiertos:

| Test | Verifica |
|------|----------|
| `test_matriz_completa` | Matriz N×N se construye correctamente |
| `test_matriz_usa_capa_satelital_por_defecto` | Aristas con `fuente=satellite` y pendiente ≥ 0 |
| `test_matriz_fallback_euclidiano_si_satelite_desactivado` | Sin estimación ni raster → `fuente=euclidean` |
| `test_analizador_calcula_pendiente` | Pipeline devuelve distancia, muestras y fuente correctas |

---

## Preparación de rasters para Suchiapa

Esta sección describe cómo **descargar, fusionar y recortar** los GeoTIFF de elevación (SRTM) y cobertura de suelo para el área operativa de Recolecta: **Suchiapa**, **Las Palmas** y **Pacú**.

### Área de interés (bounding box)

Coordenadas de referencia del depósito en el proyecto:

| Punto | Latitud | Longitud |
|-------|---------|----------|
| Centro Suchiapa (depósito demo) | 16.6257 | -93.0997 |

Bounding box recomendado con margen (~10 km) para cubrir las tres zonas:

| Límite | Valor |
|--------|-------|
| Oeste (`min_lon`) | -93.15 |
| Este (`max_lon`) | -93.05 |
| Sur (`min_lat`) | 16.58 |
| Norte (`max_lat`) | 16.68 |

Puedes ajustar el margen si agregas rutas más lejanas. Guarda estos valores; se usan en todos los pasos de recorte.

### Estructura de carpetas sugerida

```text
ag_recolecta/
└── data/
    └── rasters/
        ├── raw/                  # tiles originales sin procesar
        │   ├── srtm/
        │   └── landcover/
        └── suchiapa/             # rasters finales para el motor
            ├── srtm_suchiapa.tif
            └── landcover_suchiapa.tif
```

> **Nota:** agrega `data/rasters/` a `.gitignore` si los archivos son grandes; no subas rasters al repositorio.

---

### Paso 1 — Instalar herramientas

Necesitas **GDAL** en el sistema y **rasterio** en Python.

**Windows (OSGeo4W o conda):**

```powershell
# Opción conda (recomendada en Windows)
conda install -c conda-forge gdal rasterio

# Verificar
gdalinfo --version
python -c "import rasterio; print(rasterio.__version__)"
```

**Linux / macOS:**

```bash
sudo apt install gdal-bin    # Debian/Ubuntu
brew install gdal            # macOS

pip install "ag-recolecta[satellite]"
gdalinfo --version
```

---

### Paso 2 — Descargar SRTM (elevación)

#### Opción A — Portal interactivo (rápido)

1. Abre [https://dwtkns.com/srtm30m/](https://dwtkns.com/srtm30m/) (SRTM 30 m, NASA).
2. Navega al mapa hasta **Chiapas / Suchiapa** (~16.6°N, 93.1°W).
3. Descarga el tile que cubre la zona. Para Suchiapa suele ser **`N16W093`** (nombre puede variar según el proveedor).
4. Guarda el archivo en `data/rasters/raw/srtm/`.

El tile crudo puede venir como `.hgt`, `.tif` o `.zip`.

#### Opción B — Copernicus DEM (30 m, más reciente)

1. Regístrate en [Copernicus Data Space](https://dataspace.copernicus.eu/).
2. Busca producto **Copernicus DEM GLO-30** o **GLO-90** para el bounding box.
3. Descarga el GeoTIFF y colócalo en `data/rasters/raw/srtm/`.

#### Opción C — USGS EarthExplorer

1. [https://earthexplorer.usgs.gov/](https://earthexplorer.usgs.gov/) → dataset **SRTM 1 Arc-Second Global**.
2. Dibuja un polígono alrededor de Suchiapa.
3. Descarga y descomprime en `data/rasters/raw/srtm/`.

---

### Paso 3 — Convertir y recortar SRTM con GDAL

Si descargaste varios tiles, primero conviértelos a GeoTIFF y fusiónalos. Si ya tienes un solo `.tif`, salta a **3c**.

#### 3a — Convertir `.hgt` a GeoTIFF (si aplica)

```bash
cd data/rasters/raw/srtm

# Un tile .hgt
gdal_translate -of GTiff N16W093.hgt N16W093.tif

# O todos los .hgt del directorio (Linux/macOS)
for f in *.hgt; do gdal_translate -of GTiff "$f" "${f%.hgt}.tif"; done
```

#### 3b — Fusionar tiles (si descargaste más de uno)

```bash
gdal_merge.py -o srtm_mosaic.tif *.tif
```

En Windows PowerShell, lista los archivos explícitamente:

```powershell
gdal_merge.py -o srtm_mosaic.tif N16W093.tif N16W094.tif
```

#### 3c — Recortar al bounding box de Suchiapa

```bash
gdalwarp -te -93.15 -93.05 16.58 16.68 \
  -t_srs EPSG:4326 \
  -r bilinear \
  -co COMPRESS=LZW \
  -co TILED=YES \
  srtm_mosaic.tif \
  ../../suchiapa/srtm_suchiapa.tif
```

Si solo tienes un tile, usa ese archivo como entrada en lugar de `srtm_mosaic.tif`.

Parámetros:

| Flag | Significado |
|------|-------------|
| `-te xmin xmax ymin ymax` | Extensión en grados (WGS84): oeste, este, sur, norte |
| `-t_srs EPSG:4326` | CRS geográfico estándar (lo que espera `rasterio` con lat/lon) |
| `-r bilinear` | Remuestreo suave para elevación |
| `-co COMPRESS=LZW` | Reduce tamaño del archivo |

#### 3d — Verificar el SRTM recortado

```bash
gdalinfo ../../suchiapa/srtm_suchiapa.tif
```

Comprueba que:

- `Coordinate System` sea **WGS 84** (EPSG:4326)
- El extent cubra aproximadamente el bounding box definido
- `Band 1` tenga valores razonables (Suchiapa ~700–1200 m; no `nodata` en todo el tile)

Prueba puntual con Python:

```python
import rasterio
from rasterio.transform import rowcol

path = "data/rasters/suchiapa/srtm_suchiapa.tif"
lat, lon = 16.6257, -93.0997  # depósito demo

with rasterio.open(path) as ds:
    row, col = ds.index(lon, lat)
    elev = float(ds.read(1, window=((row, row + 1), (col, col + 1)))[0, 0])
    print(f"Elevación en depósito: {elev:.1f} m")
```

---

### Paso 4 — Descargar Land Cover (Esri 10 m)

#### Opción A — Living Atlas / ArcGIS Hub

1. Abre el dataset [Esri Global Land Cover 10m](https://livingatlas.arcgis.com/landcoverexplorer/) o el portal de Esri Land Cover 2023.
2. Acerca al área de **Suchiapa, Chiapas**.
3. Exporta o descarga el raster del tile que cubre la región (formato GeoTIFF o solicita exportación por área).
4. Guarda en `data/rasters/raw/landcover/`.

#### Opción B — Microsoft Planetary Computer (si está disponible el STAC)

```python
# Ejemplo orientativo; la URL del colección puede cambiar según la versión del dataset
import planetary_computer
import pystac_client
import stackstac

bbox = [-93.15, 16.58, -93.05, 16.68]  # oeste, sur, este, norte

catalog = pystac_client.Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1",
    modifier=planetary_computer.sign_inplace,
)
# Buscar colección "io-lulc-annual-v02" o equivalente Esri 10m
# items = catalog.search(collections=[...], bbox=bbox).item_collection()
# stackstac.stack(...) → exportar a GeoTIFF con rio.to_raster()
```

> Si la descarga vía API es compleja, la **Opción A** (export manual desde el visor) suele ser más directa para un área pequeña.

#### Opción C — Sin raster (solo desarrollo)

Si no dispones del land cover aún, deja `LANDCOVER_GEOTIFF_PATH` vacío: el motor usará `ProveedorCoberturaPorZona` automáticamente.

---

### Paso 5 — Recortar Land Cover al mismo bounding box

Usa **el mismo** `-te` que en SRTM para que ambos rasters coincidan espacialmente:

```bash
cd data/rasters/raw/landcover

gdalwarp -te -93.15 -93.05 16.58 16.68 \
  -t_srs EPSG:4326 \
  -r near \
  -co COMPRESS=LZW \
  -co TILED=YES \
  esri_landcover_tile.tif \
  ../../suchiapa/landcover_suchiapa.tif
```

| Detalle | SRTM | Land cover |
|---------|------|------------|
| Remuestreo (`-r`) | `bilinear` (continuo) | `near` (códigos de clase, sin promediar) |
| Tipo de banda | Float (metros) | Entero (códigos Esri 1–17) |

Verifica códigos en un punto urbano de Suchiapa:

```python
import rasterio

path = "data/rasters/suchiapa/landcover_suchiapa.tif"
lat, lon = 16.6257, -93.0997

with rasterio.open(path) as ds:
    row, col = ds.index(lon, lat)
    codigo = int(ds.read(1, window=((row, row + 1), (col, col + 1)))[0, 0])
    print(f"Código land cover: {codigo}")  # esperado: 1, 2 o 4 → urbano
```

Consulta la tabla de mapeo en la sección [Mapeo Esri Land Cover](#mapeo-esri-land-cover--tipoterreno) de este documento.

---

### Paso 6 — Configurar el microservicio

**Linux / macOS:**

```bash
export SRTM_GEOTIFF_PATH="$(pwd)/data/rasters/suchiapa/srtm_suchiapa.tif"
export LANDCOVER_GEOTIFF_PATH="$(pwd)/data/rasters/suchiapa/landcover_suchiapa.tif"
export SATELITE_USAR_ESTIMACION=false
export SATELITE_MUESTRAS_SEGMENTO=16

python -m uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload
```

**Windows PowerShell:**

```powershell
$env:SRTM_GEOTIFF_PATH = "$PWD\data\rasters\suchiapa\srtm_suchiapa.tif"
$env:LANDCOVER_GEOTIFF_PATH = "$PWD\data\rasters\suchiapa\landcover_suchiapa.tif"
$env:SATELITE_USAR_ESTIMACION = "false"
$env:SATELITE_MUESTRAS_SEGMENTO = "16"

python -m uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload
```

Valida que la matriz usa satélite con raster real:

```bash
python -m pytest tests/test_capa_satelital.py::test_matriz_usa_capa_satelital_por_defecto -v
```

---

### Paso 7 — Recorte visual con QGIS (alternativa sin línea de comandos)

Si prefieres interfaz gráfica:

1. **Instala QGIS** ([https://qgis.org](https://qgis.org)).
2. `Capa` → `Añadir capa` → `Añadir capa ráster` → selecciona el tile SRTM o land cover.
3. `Raster` → `Extracción` → `Recortar raster por extensión`.
4. Define la extensión con las coordenadas del bounding box (16.58 / 16.68 / -93.15 / -93.05).
5. CRS de salida: **EPSG:4326 - WGS 84**.
6. Resampling: **Bilinear** (SRTM) o **Vecino más próximo** (land cover).
7. Guarda en `data/rasters/suchiapa/` con los nombres `srtm_suchiapa.tif` y `landcover_suchiapa.tif`.

---

### Solución de problemas frecuentes

| Síntoma | Causa probable | Solución |
|---------|----------------|----------|
| `RuntimeError: No hay proveedor de elevación` | Ruta incorrecta o `SATELITE_USAR_ESTIMACION=false` sin raster | Verifica `is_file()` en la ruta; habilita estimación en dev |
| Elevación `nodata` o negativa extrema | Punto fuera del tile recortado | Amplía el bounding box y vuelve a `gdalwarp` |
| `import rasterio` falla | Extra `satellite` no instalado | `pip install "ag-recolecta[satellite]"` |
| Land cover siempre `rural` | Códigos del raster no coinciden con Esri | Revisa con `gdalinfo -stats`; ajusta `ESRI_LANDCOVER_A_TERRAIN` si usas otro producto |
| Matriz lenta con muchos puntos | Lectura repetida del raster | Reduce puntos de prueba; roadmap: caché LRU |
| CRS distinto entre rasters | Tiles en proyección distinta | Reproyecta ambos a EPSG:4326 con `gdalwarp -t_srs EPSG:4326` |

---

### Docker

Montar volumen con los rasters y pasar las variables al contenedor:

```bash
docker run -p 8001:8001 \
  -e SRTM_GEOTIFF_PATH=/data/srtm_suchiapa.tif \
  -e LANDCOVER_GEOTIFF_PATH=/data/landcover_suchiapa.tif \
  -e SATELITE_USAR_ESTIMACION=false \
  -v /ruta/local/ag_recolecta/data/rasters/suchiapa:/data \
  ag-recolecta
```

---

## Limitaciones actuales

| Aspecto | Estado |
|---------|--------|
| Interpolación del tramo | Lineal en lat/lon (no gran círculo por muestra) |
| DEM estimado | Heurístico; no sustituye SRTM en producción |
| Land cover por zona | Aproximación; microzonas bosque/agua son sintéticas |
| OSRM / red vial | No integrado; previsto en fase posterior |
| Caché de elevación | Sin caché en memoria; cada arista relee raster |
| Resolución temporal | Land cover estático; no refleja cambios estacionales |

---

## Roadmap de la capa

1. **Caché LRU** por celda raster para matrices grandes.
2. **Interpolación geodésica** (slerp) en lugar de lineal.
3. **Descarga automática** de tiles SRTM/Esri por bounding box de la instancia.
4. **Fusión OSRM + satélite**: distancia en red vial + penalización por pendiente/bosque.
5. **Calibración GPS**: ajustar factores de terreno con tracks reales de camiones.

---

## Referencias en el código

- Cascada de costos: `services/costos/constructor_matriz_costos.py`
- Pipeline satelital: `services/costos/satellite/analizador_tramo_satelital.py`
- Constantes de costo: `domain/constants.py`
- Enum de fuentes: `domain/enums.py` → `FuenteCosto`
