import os
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException, Query

app = FastAPI(title="Agent Builder Postgres Proxy")

# Зчитуємо єдину змінну оточення DATABASE_URL, яку ти додаси в Render
DATABASE_URL = os.environ.get("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("Помилка: Змінна оточення DATABASE_URL не налаштована в Render!")


# Функція для швидкого підключення та виконання запиту
def fetch_data_from_db(section_name: str):
    # Користуємось контекстним менеджером, щоб з'єднання автоматично закривалося
    with psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            # Використовуємо безпечний параметризований SQL-запит (захист від SQL-ін'єкцій)
            query = "SELECT kontent, url FROM chunks_rows WHERE sekcja = %s;"
            cur.execute(query, (section_name,))
            return cur.fetchall()


@app.get("/api/content")
def get_content(section: str = Query(..., description="Назва секції для фільтрації")):
    try:
        rows = fetch_data_from_db(section)

        if not rows:
            return {"status": "success", "data": [], "message": f"Секцію '{section}' не знайдено."}

        return {
            "status": "success",
            "data": rows
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)