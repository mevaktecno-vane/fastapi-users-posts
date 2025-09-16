from __future__ import annotations
from datetime import date
from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .database import Base, engine, get_db
from . import models, schemas, database

app = FastAPI(title="Mini Users App")
templates = Jinja2Templates(directory="app/templates")

# Crear tablas al iniciar


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/", response_class=HTMLResponse)
def root():
    return RedirectResponse(url="/users/new", status_code=302)

# --- POSTS ---


@app.get("/posts/new", response_class=HTMLResponse)
def new_post_form(request: Request):
    return templates.TemplateResponse("post_form.html", {"request": request})


@app.post("/posts")
def create_post(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    date: date = Form(...),
    db: Session = Depends(get_db)
):
    post = models.Post(title=title, content=content, date=date)
    db.add(post)
    db.commit()
    db.refresh(post)
    return RedirectResponse(url="/posts/new", status_code=303)


@app.post("/api/posts", response_model=schemas.PostOut)
def api_create_post(post: schemas.PostCreate, db: Session = Depends(get_db)):
    db_post = models.Post(**post.model_dump())
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

# ----------- HTML Form -----------


@app.get("/users/new", response_class=HTMLResponse)
def new_user_form(request: Request):
    return templates.TemplateResponse("user_form.html", {"request": request, "error": None})


@app.post("/users", response_class=HTMLResponse)
def create_user_from_form(
    request: Request,
    name: str = Form(...),
    surname: str = Form(...),
    email: str = Form(...),
    age: int | None = Form(default=None),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    # Validaciones mínimas del lado servidor (además de HTML5)
    if len(name) < 3 or len(name) > 50:
        return templates.TemplateResponse("user_form.html", {"request": request, "error": "Nombre debe tener entre 3 y 50 caracteres."}, status_code=400)

    if len(surname) < 3 or len(surname) > 50:
        return templates.TemplateResponse("user_form.html", {"request": request, "error": "Apellido debe tener entre 3 y 50 caracteres."}, status_code=400)

    # Validar formato de email con Pydantic reutilizando el schema
    try:
        schemas.UserCreate(name=name, email=email)
    except Exception:
        return templates.TemplateResponse("user_form.html", {"request": request, "error": "Email inválido."}, status_code=400)

    if age is not None and (age < 1 or age > 100):
        return templates.TemplateResponse("user_form.html", {"request": request, "error": "Edad debe estar entre 1 y 100."}, status_code=400)

    if len(password) < 6 or len(password) > 20:
        return templates.TemplateResponse("user_form.html", {"request": request, "error": "Contraseña debe tener entre 6 y 20 caracteres."}, status_code=400)

    user = models.User(name=name, surname=surname,
                       email=email, age=age, password=password)
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        return templates.TemplateResponse("user_form.html", {"request": request, "error": "Email ya registrado."}, status_code=400)

    return HTMLResponse(f"""<html><body><h3>Usuario creado</h3>
    <p>ID: {user.id}</p><p>Nombre: {user.name}</p><p>Email: {user.email}</p>
    <a href='/users/new'>Crear otro</a></body></html>""", status_code=201)

# ----------- API JSON -----------


@app.post("/api/users", response_model=schemas.UserOut, status_code=201)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    user = models.User(name=payload.name, surname=payload.surname,
                       email=payload.email, age=payload.age, password=payload.password)
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Email ya registrado")
    return user


@app.get("/api/users", response_model=list[schemas.UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(models.User).order_by(models.User.id.asc()).all()
