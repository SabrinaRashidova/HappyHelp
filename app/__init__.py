from fastapi import FastAPI

app = FastAPI(
    title="HappyHelp API",
    description = "A voice AI assisstant for pharmacy delivery support",
    version = "1.0.0"
)

@app.get("/")
def home():
    return {"message": "Welcome to HappyHelp!"}