# Дневник читателя

Веб-приложение для ведения списка книг и читательских заметок. Можно добавлять книги, менять статус чтения, ставить оценки и сохранять цитаты с номерами страниц.

## Как запустить

Локально через Python:
- pip install -r requirements.txt
- uvicorn app.main:app --reload

Через Docker:
- docker build -t reading-diary-app .
- docker run -d -p 8000:8000 reading-diary-app

После запуска приложение доступно по адресу http://localhost:8000.
