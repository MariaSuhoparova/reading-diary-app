import os
import pytest
from fastapi.testclient import TestClient

# Используем отдельную тестовую базу данных
os.environ["DB_PATH"] = "test_diary_M_S_7.db"

from app.main import app
from app.database import create_tables

@pytest.fixture(autouse=True)
def clean_db():
    if os.path.exists("test_diary_M_S_7.db"):
        os.remove("test_diary_M_S_7.db")
    create_tables()
    yield
    if os.path.exists("test_diary_M_S_7.db"):
        os.remove("test_diary_M_S_7.db")

client = TestClient(app)

def test_add_and_list_books():
    response = client.post("/books", json={"title": "Преступление и наказание", "author": "Ф. Достоевский"})
    assert response.status_code == 201
    assert response.json()["title"] == "Преступление и наказание"

    list_res = client.get("/books")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

def test_update_book():
    create_res = client.post("/books", json={"title": "Евгений Онегин", "author": "А. Пушкин"})
    book_id = create_res.json()["id"]

    update_res = client.patch(f"/books/{book_id}", json={"status": "finished", "rating": 5})
    assert update_res.status_code == 200
    assert update_res.json()["status"] == "finished"
    assert update_res.json()["rating"] == 5

def test_add_and_get_notes():
    create_res = client.post("/books", json={"title": "Война и мир", "author": "Л. Толстой"})
    book_id = create_res.json()["id"]

    note_res = client.post(f"/books/{book_id}/notes", json={"text": "Важная цитата", "page": 45})
    assert note_res.status_code == 201

    notes_list = client.get(f"/books/{book_id}/notes")
    assert notes_list.status_code == 200
    assert len(notes_list.json()) == 1
    assert notes_list.json()[0]["page"] == 45

def test_book_not_found():
    res = client.patch("/books/9999", json={"rating": 4})
    assert res.status_code == 404

def test_note_for_nonexistent_book():
    res = client.post("/books/9999/notes", json={"text": "Заметка к несуществующей книге", "page": 10})
    assert res.status_code == 404

def test_invalid_rating():
    create_res = client.post("/books", json={"title": "Идиот", "author": "Ф. Достоевский"})
    book_id = create_res.json()["id"]

    # Оценка больше 5
    res_high = client.patch(f"/books/{book_id}", json={"rating": 10})
    assert res_high.status_code == 422

    # Оценка меньше 1
    res_low = client.patch(f"/books/{book_id}", json={"rating": 0})
    assert res_low.status_code == 422

def test_invalid_status():
    res = client.post("/books", json={"title": "Ревизор", "author": "Н. Гоголь", "status": "unknown"})
    assert res.status_code == 422

