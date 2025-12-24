from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2
from werkzeug.security import generate_password_hash

app = FastAPI()

# ---------------- DB CONNECTION ----------------
def get_db():
    return psycopg2.connect(
        database="fastapi_users",
        user="postgres",
        password="manoj_gunda",
        host="localhost",
        port="5432"
    )

# ---------------- REQUEST MODEL ----------------
class UserRegister(BaseModel):
    name: str
    email: str
    password: str

# ---------------- REGISTER USER ----------------
@app.post("/register")
def register_user(user: UserRegister):
    hashed_password = generate_password_hash(user.password)

    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO users (name, email, password)
            VALUES (%s, %s, %s)
            """,
            (user.name, user.email, hashed_password)
        )
        conn.commit()
        return {"message": "User registered successfully"}
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Email already exists")
    finally:
        cursor.close()
        conn.close()

# ---------------- GET ALL USERS ----------------
@app.get("/users")
def get_users():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, email FROM users")
    users = cursor.fetchall()

    cursor.close()
    conn.close()

    return [
        {"id": u[0], "name": u[1], "email": u[2]}
        for u in users
    ]

# ---------------- HOME ----------------
@app.get("/")
def home():
    return {"message": "FastAPI + PostgreSQL running 🚀"}
