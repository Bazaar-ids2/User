# Puesta en marcha rápida

## 1. Crear y activar entorno virtual

### Linux / macOS
```bash
python3 -m venv venv
source venv/bin/activate
```


## 2. Instalar dependencias de Python

Si ya existe `requirements.txt`:

```bash
pip install -r requirements.txt
```

## 3. Levantar PostgreSQL con Docker Compose

Desde la raíz del proyecto:

```bash
docker compose up -d
```

Para verificar que quedó corriendo:

```bash
docker compose ps
```

## 4. Levantar FastAPI

Con el entorno virtual activo:

```bash
uvicorn app.main:app --reload
```

## 5. Probar la API

Abrí en el navegador:

```text
http://127.0.0.1:8000/docs
```

Ahí vas a ver la documentación Swagger y vas a poder probar los endpoints.
