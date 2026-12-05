from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import Optional
from app.database import get_connection, create_tables

app = FastAPI(title="Дневник читателя", version="1.0.0")
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Создаём таблицы при запуске сервера
@app.on_event("startup")
def on_startup():
    create_tables()

# Модели данных для проверки входящих запросов
class BookInput(BaseModel):
    title: str
    author: str
    status: str = Field(default="planned", pattern="^(planned|reading|finished)$")
    rating: Optional[int] = Field(default=None, ge=1, le=5)

class BookUpdate(BaseModel):
    status: Optional[str] = Field(default=None, pattern="^(planned|reading|finished)$")
    rating: Optional[int] = Field(default=None, ge=1, le=5)

class NoteInput(BaseModel):
    text: str
    page: Optional[int] = Field(default=None, ge=1)

# Веб-интерфейс приложения
@app.get("/", response_class=HTMLResponse)
def main_page():
    return """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Дневник читателя</title>
        <style>
            * { box-sizing: border-box; }
            body {
                font-family: system-ui, -apple-system, sans-serif;
                background: linear-gradient(135deg, #fff1f2 0%, #fce7f3 50%, #fdf2f8 100%);
                color: #4c0519;
                max-width: 760px;
                margin: 40px auto;
                padding: 0 20px;
                min-height: 100vh;
            }
            h1 {
                color: #881337;
                font-size: 30px;
                padding-bottom: 12px;
                border-bottom: 3px solid #f472b6;
                margin-bottom: 24px;
            }
            h2 {
                color: #9d174d;
                font-size: 19px;
                margin-top: 28px;
            }
            .box {
                background: #ffffff;
                border: 1px solid #fbcfe8;
                border-top: 4px solid #ec4899;
                border-radius: 16px;
                padding: 22px;
                margin-bottom: 22px;
                box-shadow: 0 10px 25px -5px rgba(236, 72, 153, 0.12);
            }
            .box h2 { margin-top: 0; color: #be185d; }
            .field { margin-bottom: 14px; }
            label {
                display: block;
                font-size: 13px;
                font-weight: 600;
                margin-bottom: 6px;
                color: #9d174d;
            }
            input, select, textarea {
                width: 100%;
                padding: 10px 14px;
                border: 1.5px solid #f9a8d4;
                border-radius: 10px;
                font-size: 14px;
                background: #fff9fb;
                color: #4c0519;
                transition: border-color 0.2s, box-shadow 0.2s;
            }
            input:focus, select:focus, textarea:focus {
                outline: none;
                border-color: #db2777;
                background: #ffffff;
                box-shadow: 0 0 0 3px rgba(236, 72, 153, 0.15);
            }
            button {
                padding: 11px 22px;
                background: linear-gradient(135deg, #f472b6 0%, #db2777 100%);
                color: #ffffff;
                border: none;
                border-radius: 10px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                box-shadow: 0 4px 12px rgba(219, 39, 119, 0.25);
                transition: transform 0.15s, box-shadow 0.15s;
            }
            button:hover {
                transform: translateY(-1px);
                box-shadow: 0 6px 16px rgba(219, 39, 119, 0.35);
            }
            .book-card {
                background: #ffffff;
                border: 1px solid #fbcfe8;
                border-left: 5px solid #f472b6;
                border-radius: 16px;
                padding: 18px 22px;
                margin-bottom: 16px;
                box-shadow: 0 4px 15px rgba(236, 72, 153, 0.06);
            }
            .book-card h3 { margin: 0 0 8px; color: #881337; }
            .book-card ul {
                margin: 8px 0 0;
                padding-left: 20px;
                color: #4c0519;
            }
            .book-card li { margin-bottom: 4px; }
        </style>



    </head>
    <body>
        <h1>Дневник читателя</h1>
        
        <div class="box">
            <h2>Добавить книгу</h2>
            <form id="addBookForm">
                <div class="field">
                    <label for="bookTitle">Название книги</label>
                    <input type="text" id="bookTitle" required>
                </div>
                <div class="field">
                    <label for="bookAuthor">Автор</label>
                    <input type="text" id="bookAuthor" required>
                </div>
                <div class="field">
                    <label for="bookStatus">Статус чтения</label>
                    <select id="bookStatus">
                        <option value="planned">В планах</option>
                        <option value="reading">Читаю сейчас</option>
                        <option value="finished">Прочитано</option>
                    </select>
                </div>
                <div class="field">
                    <label for="bookRating">Оценка (от 1 до 5, необязательно)</label>
                    <input type="number" id="bookRating" min="1" max="5">
                </div>
                <button type="submit">Сохранить книгу</button>
            </form>
        </div>

        <div class="box">
            <h2>Добавить заметку к книге</h2>
            <form id="addNoteForm">
                <div class="field">
                    <label for="noteBookId">Выберите книгу</label>
                    <select id="noteBookId" required></select>
                </div>
                <div class="field">
                    <label for="noteText">Текст заметки или цитата</label>
                    <textarea id="noteText" rows="3" required></textarea>
                </div>
                <div class="field">
                    <label for="notePage">Номер страницы (необязательно)</label>
                    <input type="number" id="notePage" min="1">
                </div>
                <button type="submit">Добавить заметку</button>
            </form>
        </div>

        <h2>Мои книги и заметки</h2>
        <div id="booksContainer">Загрузка...</div>

        <script>
            const statusNames = {
                'planned': 'В планах',
                'reading': 'Читаю сейчас',
                'finished': 'Прочитано'
            };

            async function loadAll() {
                const res = await fetch('/books');
                const books = await res.json();
                
                const container = document.getElementById('booksContainer');
                const select = document.getElementById('noteBookId');
                
                if (books.length === 0) {
                    container.innerHTML = '<p>Список книг пока пуст.</p>';
                    select.innerHTML = '<option value="">Нет доступных книг</option>';
                    return;
                }

                select.innerHTML = books.map(b => 
                    `<option value="${b.id}">${b.title} (${b.author})</option>`
                ).join('');

                let html = '';
                for (const b of books) {
                    const notesRes = await fetch(`/books/${b.id}/notes`);
                    const notes = await notesRes.json();
                    const notesHtml = notes.length > 0 
                        ? '<ul>' + notes.map(n => `<li>${n.text} ${n.page ? '(стр. ' + n.page + ')' : ''}</li>`).join('') + '</ul>'
                        : '<p><i>Заметок пока нет</i></p>';

                    html += `
                        <div class="book-card">
                            <h3>${b.title} — ${b.author}</h3>
                            <p>Статус: <b>${statusNames[b.status]}</b> | Оценка: <b>${b.rating || 'нет'}</b></p>
                            <div><b>Заметки:</b>${notesHtml}</div>
                        </div>
                    `;
                }
                container.innerHTML = html;
            }

            document.getElementById('addBookForm').onsubmit = async (e) => {
                e.preventDefault();
                const ratingVal = document.getElementById('bookRating').value;
                await fetch('/books', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        title: document.getElementById('bookTitle').value,
                        author: document.getElementById('bookAuthor').value,
                        status: document.getElementById('bookStatus').value,
                        rating: ratingVal ? Number(ratingVal) : null
                    })
                });
                e.target.reset();
                loadAll();
            };

            document.getElementById('addNoteForm').onsubmit = async (e) => {
                e.preventDefault();
                const bookId = document.getElementById('noteBookId').value;
                if (!bookId) return;
                const pageVal = document.getElementById('notePage').value;
                await fetch(`/books/${bookId}/notes`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        text: document.getElementById('noteText').value,
                        page: pageVal ? Number(pageVal) : null
                    })
                });
                e.target.reset();
                loadAll();
            };

            loadAll();
        </script>
    </body>
    </html>
    """

# API: Добавить книгу
@app.post("/books", status_code=201)
def add_book(book: BookInput):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO books_M_S_7 (title, author, status, rating) VALUES (?, ?, ?, ?)",
        (book.title, book.author, book.status, book.rating)
    )
    book_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return {"id": book_id, **book.model_dump()}

# API: Получить все книги
@app.get("/books")
def get_books():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM books_M_S_7").fetchall()
    conn.close()
    return [dict(row) for row in rows]

# API: Обновить статус или оценку книги
@app.patch("/books/{book_id}")
def edit_book(book_id: int, data: BookUpdate):
    conn = get_connection()
    book = conn.execute("SELECT * FROM books_M_S_7 WHERE id = ?", (book_id,)).fetchone()
    if not book:
        conn.close()
        raise HTTPException(status_code=404, detail="Книга не найдена")
    
    updated_status = data.status if data.status is not None else book["status"]
    updated_rating = data.rating if data.rating is not None else book["rating"]
    
    conn.execute(
        "UPDATE books_M_S_7 SET status = ?, rating = ? WHERE id = ?",
        (updated_status, updated_rating, book_id)
    )
    conn.commit()
    conn.close()
    return {
        "id": book_id,
        "title": book["title"],
        "author": book["author"],
        "status": updated_status,
        "rating": updated_rating
    }

# API: Добавить заметку к книге
@app.post("/books/{book_id}/notes", status_code=201)
def add_note(book_id: int, note: NoteInput):
    conn = get_connection()
    book = conn.execute("SELECT id FROM books_M_S_7 WHERE id = ?", (book_id,)).fetchone()
    if not book:
        conn.close()
        raise HTTPException(status_code=404, detail="Книга не найдена")
    
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notes_M_S_7 (book_id, text, page) VALUES (?, ?, ?)",
        (book_id, note.text, note.page)
    )
    note_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return {"id": note_id, "book_id": book_id, **note.model_dump()}

# API: Получить заметки конкретной книги
@app.get("/books/{book_id}/notes")
def get_notes(book_id: int):
    conn = get_connection()
    rows = conn.execute("SELECT * FROM notes_M_S_7 WHERE book_id = ?", (book_id,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]
