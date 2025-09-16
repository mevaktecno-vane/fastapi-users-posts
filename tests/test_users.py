import os
# Importante: configurar DB de tests **antes** de importar la app
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

# Crear las tablas en la DB de tests
Base.metadata.create_all(bind=engine)
client = TestClient(app)

def test_create_user_json_success():
    payload = {"name": "Juan Perez", "email": "juan@example.com"}
    r = client.post("/api/users", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["id"] >= 1
    assert data["name"] == "Juan Perez"
    assert data["email"] == "juan@example.com"

def test_create_user_json_invalid_email():
    payload = {"name": "Maria", "email": "no-es-email"}
    r = client.post("/api/users", json=payload)
    assert r.status_code == 422  # Pydantic valida formato de email en request body

def test_create_user_json_duplicate_email():
    payload = {"name": "A", "email": "dup@example.com"}
    # Primero válido
    r1 = client.post("/api/users", json={"name": "Alice", "email": "dup@example.com"})
    assert r1.status_code == 201
    # Segundo debería fallar por constraint único
    r2 = client.post("/api/users", json={"name": "Alicia", "email": "dup@example.com"})
    assert r2.status_code == 400
    assert r2.json()["detail"] == "Email ya registrado"

def test_list_users():
    r = client.get("/api/users")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_create_user_form_success():
    form = {"name": "Carlos", "email": "carlos@example.com"}
    r = client.post("/users", data=form, headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert r.status_code == 201
    assert "Usuario creado" in r.text
