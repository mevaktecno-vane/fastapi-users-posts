# Lab: Formulario de Usuario + DB + CI (FastAPI)

**Objetivo pedagógico**  
Construir un servicio FastAPI que:
1) muestre un **formulario HTML** para crear usuarios,  
2) **guarde** los datos en una **base SQLite**,  
3) exponga endpoints JSON equivalentes,  
4) tenga **tests** que validen la lógica y validaciones,  
5) incluya **CI** (GitHub Actions) para ejecutar tests en cada push/PR.

---

## Stack
- FastAPI + Pydantic v2
- SQLAlchemy 2.x + SQLite
- Jinja2 (templates para el formulario)
- Pytest (tests)
- Dockerfile + CI de GitHub Actions

## Para qué (propósito)
- Practicar **validación**, **persistencia** y **automatización** (CI) en un caso “CRUD mínimo”.
- Ver de punta a punta: UI simple → API → DB → Tests → CI.

## Cómo correr local
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
# Navegar a http://127.0.0.1:8000/users/new
```

## Cómo correr tests
```bash
pytest -q
```

## Docker
```bash
docker build -t mini-users-app:dev .
docker run --rm -p 8000:8000 mini-users-app:dev
# Navegar a http://127.0.0.1:8000/users/new
```

## Estructura
```
app/
  database.py
  models.py
  schemas.py
  main.py
  templates/
    user_form.html
tests/
  test_users.py
.github/workflows/
  ci.yml
Dockerfile
requirements.txt
```

---

## Validaciones cubiertas
- `name`: 3–50 caracteres.
- `email`: formato válido y **único**.
- El test crea un usuario válido, prueba invalidez de email y bloquea duplicados.

---

## Notas docentes (explicar “para qué” y “qué se hace”)
- **Formulario** (para qué): gatillar un flujo realista de carga manual.  
  **Qué se hace**: GET muestra HTML; POST procesa `application/x-www-form-urlencoded` y persiste.
- **API JSON** (para qué): automatizar integraciones y permitir testing claro.  
  **Qué se hace**: POST/GET a `/api/users` con schemas Pydantic.
- **DB** (para qué): persistencia real con constraints (único por email).  
  **Qué se hace**: SQLite con SQLAlchemy y `UniqueConstraint` a nivel modelo.
- **Tests** (para qué): garantía de calidad y regresión.  
  **Qué se hace**: usar `TestClient` para endpoints JSON y form, asserts de status y contenido.
- **CI** (para qué): control automático en cada push/PR.  
  **Qué se hace**: GitHub Actions instala deps, corre `pytest` y reporta “verde/rojo”.
