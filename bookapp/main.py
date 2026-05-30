import sqlite3
from pathlib import Path
from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

app = FastAPI()
templates = Jinja2Templates(directory="templates")
DB = "books.db"


def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                isbn TEXT,
                year INTEGER,
                genre TEXT
            )
        """)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def list_books(request: Request):
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        books = con.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    return templates.TemplateResponse(request, "index.html", {"books": books})


@app.get("/add")
def add_form(request: Request):
    return templates.TemplateResponse(request, "form.html")


@app.post("/add")
def add_book(
    title: str = Form(...),
    author: str = Form(...),
    isbn: str = Form(""),
    year: int = Form(None),
    genre: str = Form(""),
):
    with sqlite3.connect(DB) as con:
        con.execute(
            "INSERT INTO books (title, author, isbn, year, genre) VALUES (?, ?, ?, ?, ?)",
            (title, author, isbn or None, year, genre or None),
        )
    return RedirectResponse("/", status_code=303)
