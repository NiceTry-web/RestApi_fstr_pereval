from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
import os
import psycopg2
import json

app = FastAPI(title="FSTR Pereval API")

#Модель данных

class PerevalData(BaseModel):
    beautyTitle: str
    title: str
    other_titles: str | None = None
    connect: str | None = None
    add_time: datetime
    user: dict
    coords: dict
    level: dict
    images: list

def get_connection():
    return psycopg2.connect(
        host=os.getenv("FSTR_DB_HOST"),
        port=os.getenv("FSTR_DB_PORT"),
        user=os.getenv("FSTR_DB_LOGIN"),
        password=os.getenv("FSTR_DB_PASS"),
        dbname=os.getenv("FSTR_DB_NAME", "pereval")
    )

@app.post("/submitData")
def submit_data(data: PerevalData):
    
    """Добавляет новый перевал в БД со статусом 'new'."""

    try:
        conn = get_connection()
        cur = conn.cursor()

        raw_data = {
            "beautyTitle": data.beautyTitle,
            "title": data.title,
            "other_titles": data.other_titles,
            "connect": data.connect,
            "add_time": str(data.add_time),
            "user": data.user,
            "coords": data.coords,
            "level": data.level
        }

        images_json = json.dumps({"images": data.images}, ensure_ascii=False)

        cur.execute("""
            INSERT INTO pereval_added (date_added, raw_data, images, status)
            VALUES (%s, %s, %s, %s)
            RETURNING id;
        """, (datetime.now(), json.dumps(raw_data, ensure_ascii=False), images_json, 'new'))

        new_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()

        return {"status": 200, "message": "success", "id": new_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
