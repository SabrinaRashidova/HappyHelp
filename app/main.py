from fastapi import FastAPI
from sqlalchemy import text
from app.database import engine

app = FastAPI(
    title="HappyHelp API",
    description = "A voice AI assisstant for pharmacy delivery support",
    version = "1.0.0"
)

@app.get("/")
def home():
    return {"message": "Welcome to HappyHelp!"}

@app.get("/test-db")
def test_db():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
            return {"message": "Successfully connected to Supabase!"}
    except Exception as e:
        return {"error": str(e)}