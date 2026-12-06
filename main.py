from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
from contextlib import closing

app = FastAPI()

# 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化数据库
def init_db():
    with closing(sqlite3.connect('water.db')) as conn:
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    target INTEGER,
                    cup_ml INTEGER
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS records (
                    date TEXT,
                    cups INTEGER,
                    PRIMARY KEY (date)
                )
            ''')
init_db()

# 接收的数据格式
class RecordUpdate(BaseModel):
    cups: int

# 1. 保存今日喝水次数
@app.post("/api/records/{date}")
def save_record(date: str, data: RecordUpdate):
    with closing(sqlite3.connect('water.db')) as conn:
        with conn:
            conn.execute('''
                INSERT INTO records (date, cups) VALUES (?, ?)
                ON CONFLICT(date) DO UPDATE SET cups=excluded.cups
            ''', (date, data.cups))
    return {"status": "ok", "date": date, "cups": data.cups}

# 2. 获取所有记录（用于日历页和同步）
@app.get("/api/records")
def get_records():
    with closing(sqlite3.connect('water.db')) as conn:
        conn.row_factory = sqlite3.Row
        records = conn.execute('SELECT * FROM records').fetchall()
        return {r['date']: r['cups'] for r in records}
