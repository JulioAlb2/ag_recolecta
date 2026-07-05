# AG Recolecta

Microservicio de **optimización de rutas** para camiones recolectores de basura en Suchiapa, Chiapas (y comunidades aledañas como Las Palmas y Pacú). Utiliza un **Algoritmo Genético (AG) multi-objetivo** que minimiza consumo de combustible y desgaste de llantas, respetando la capacidad de la flota y penalizando incidencias en tiempo real.

Forma parte del ecosistema **Recolecta** junto al backend Go (`gin-backend`), la app móvil Flutter y el panel web.

---

## ¿Para qué se usa?

| Caso de uso | Descripción |
|-------------|-------------|
| **Planificar rutas** | Recibe puntos de recolección (lat/lon), flota y pesos de optimización; devuelve el orden de visita por camión. |
| **Integrar con el backend** | La respuesta incluye `json_ruta`, compatible con el campo homónimo de la entidad `Ruta` en PostgreSQL. |
| **Refinar en caliente** | Ante incidencias (velorio, calle bloqueada, basura no recogible), re-optimiza sin reiniciar desde cero. |
| **Aprender de GPS real** | (Capa preparada) Prioriza tramos medidos en campo sobre estimaciones euclidianas. |

### Lo que hace hoy (v0.1)

- Matriz de costos N×N precalculada (Haversine + factor por zona).
- AG capacitado (CVRP) con elitismo, torneo, crossover OX y mutación.
- API REST con FastAPI.
- Refinamiento por incidencias.

### Próximas fases (roadmap)

- Datos satelitales (SRTM, cobertura de suelo).
- OSRM para polilíneas en calle.
- Integración directa con `gin-backend`.
- Persistencia de jobs en Redis.

---

## Requisitos

- Python **3.11+**
- pip

Opcional: Docker

---

## Instalación

```bash
cd ag_recolecta
python -m pip install -r requirements.txt
```

---

## Cómo levantarlo

### Modo desarrollo (local)

Desde la raíz del proyecto (`ag_recolecta`):

```bash
python -m uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload
```

Variables de entorno opcionales:

| Variable | Default | Descripción |
|----------|---------|-------------|
| `AG_HOST` | `0.0.0.0` | Host de escucha |
| `AG_PORT` | `8001` | Puerto HTTP |

### Con Docker

```bash
docker build -t ag-recolecta .
docker run -p 8001:8001 ag-recolecta
```

### Verificar que está activo

```bash
curl http://127.0.0.1:8001/health
```

Respuesta esperada:

```json
{"status": "ok", "service": "ag-recolecta"}
```

### Documentación interactiva

- Swagger UI: [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs)
- ReDoc: [http://127.0.0.1:8001/redoc](http://127.0.0.1:8001/redoc)

---

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/optimizar` | Optimización completa de rutas |
| `POST` | `/optimizar/refinar` | Refinamiento tras una incidencia |
| `GET` | `/optimizar/{job_id}` | Estado de un job previo |

---

## Ejemplo de uso

### Optimizar rutas

```http
POST /optimizar
Content-Type: application/json
```

```json
{
  "deposito": {
    "id": "DEPOT",
    "coordenada": { "lat": 16.6257, "lon": -93.0997 },
    "zona": "suchiapa"
  },
  "puntos": [
    {
      "id": "P1",
      "coordenada": { "lat": 16.6267, "lon": -93.0987 },
      "basura_kg_estimada": 120,
      "tipo": "residencial"
    },
    {
      "id": "P2",
      "coordenada": { "lat": 16.6247, "lon": -93.1007 },
      "basura_kg_estimada": 150,
      "tipo": "comercial"
    }
  ],
  "camiones": [
    { "id": "C1", "capacidad_kg": 1000, "placa": "ABC-123" }
  ],
  "configuracion": {
    "pesos": { "combustible": 0.6, "llantas": 0.4 },
    "poblacion": 100,
    "generaciones": 300,
    "semilla": 42
  },
  "ruta_id_backend": 1
}
```

### Respuesta (resumen)

```json
{
  "job_id": "uuid-del-job",
  "estado": "completado",
  "modo": "inicial",
  "json_ruta": [
    {
      "id": "P1",
      "lat": 16.6267,
      "lng": -93.0987,
      "orden": 1,
      "nombre": "P1",
      "camion_id": "C1"
    }
  ],
  "rutas": [
    {
      "camion_id": "C1",
      "puntos": [{ "id": "P1", "lat": 16.6267, "lon": -93.0987, "orden": 1, "camion_id": "C1" }]
    }
  ],
  "fitness": {
    "fitness": 1234.5,
    "combustible_total": 800.0,
    "llantas_total": 600.0,
    "penalizaciones_total": 0.0,
    "es_factible": true,
    "puntos_sin_cubrir": 0,
    "exceso_capacidad_kg": 0.0
  }
}
```

El campo **`json_ruta`** puede guardarse directamente en el backend Recolecta para que la app móvil lo consuma.

### Refinar tras incidencia

```http
POST /optimizar/refinar
Content-Type: application/json
```

```json
{
  "job_id": "uuid-del-job-anterior",
  "incidencia": {
    "id": "INC-1",
    "tipo": "velorio",
    "lat": 16.626,
    "lon": -93.099,
    "punto_id": "P2"
  }
}
```

Tipos de incidencia: `velorio`, `mantenimiento`, `basura_no_recogible`.

Zonas soportadas: `suchiapa`, `las_palmas`, `pacu`.

---

## Estructura del proyecto

```
ag_recolecta/
├── api/                    # Capa HTTP (FastAPI)
│   ├── main.py
│   ├── routers/
│   ├── schemas/
│   ├── mappers/
│   └── services/
├── domain/                 # Entidades y reglas de negocio
│   ├── entities/
│   │   ├── geografia/
│   │   ├── costos/
│   │   ├── incidencias/
│   │   ├── algoritmo_genetico/
│   │   └── aprendizaje/
│   ├── enums.py
│   └── constants.py
├── services/               # Lógica de optimización
│   ├── costos/
│   ├── algoritmo_genetico/
│   └── optimizacion/
├── tests/
├── Dockerfile
├── requirements.txt
└── pyproject.toml
```

---

## Tests

```bash
python -m pytest tests/ -q
```

Incluye pruebas de matriz de costos, motor AG, API HTTP y refinamiento por incidencias.

---

## Integración con Recolecta

Flujo previsto:

1. El **gin-backend** recibe puntos de recolección y flota.
2. Llama a `POST http://ag-recolecta:8001/optimizar`.
3. Persiste `json_ruta` en la entidad `Ruta`.
4. La **app Flutter** consume la ruta optimizada vía `/api/rutas/activas`.
5. Si hay incidencia en campo, el backend llama a `/optimizar/refinar`.

---

## Modelo de costos (resumen)

```
combustible = distancia × (1 + pendiente × 0.5) × factor_terreno
llantas     = distancia × (1 + pendiente × 0.3) × factor_terreno
fitness     = w1·combustible + w2·llantas + penalizaciones   (minimizar)
```

Factores de terreno: urbano `1.0`, rural `1.3`, bosque `2.0`, agua (intransitable) `999`.

Penalizaciones por defecto: velorio `+10000`, mantenimiento `+1000`, basura no recogible `+500`.

---

## Licencia

Uso interno — proyecto Recolecta, 9no semestre / integrador.
