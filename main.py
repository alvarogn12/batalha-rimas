from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import requests
import os
import random

from dotenv import load_dotenv
from database import engine, SessionLocal
from models import Base, Ranking

# ==========================
# CONFIG
# ==========================
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1/"
    "models/gemini-1.5-flash-latest:generateContent"
)

Base.metadata.create_all(bind=engine)

# ==========================
# APP
# ==========================
app = FastAPI()
last_rhyme = ""

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================
# MODELS
# ==========================
class RhymeInput(BaseModel):
    rhyme: str

# ==========================
# ROUTES
# ==========================
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    db = SessionLocal()
    ranking = (
        db.query(Ranking)
        .order_by(Ranking.pontuacao.desc())
        .limit(5)
        .all()
    )
    db.close()

    return templates.TemplateResponse(
        "index.html",
        {"request": request, "ranking": ranking}
    )


@app.post("/battle")
def battle(data: RhymeInput):
    global last_rhyme

    user_rhyme = data.rhyme.strip()

    # ❌ Se estiver vazio
    if not user_rhyme:
        return JSONResponse(
            {"warning": "Escreva uma rima antes de enviar."},
            status_code=400
        )

    # ❌ Se repetir a mesma rima
    if user_rhyme == last_rhyme:
        return JSONResponse(
            {"warning": "Mude a rima para continuar a batalha."},
            status_code=400
        )

    last_rhyme = user_rhyme

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            "Você é um MC de batalha de rap brasileiro experiente. "
                            "Responda com TOTAL liberdade criativa. "
                            "Use metáforas, punchlines, ironia e flow variado.\n\n"
                            f"Rima do oponente:\n{user_rhyme}"
                        )
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 1.1,
            "topP": 0.95,
            "topK": 50,
            "maxOutputTokens": 200
        }
    }

    try:
        response = requests.post(
            GEMINI_URL,
            params={"key": GEMINI_API_KEY},
            json=payload,
            timeout=10
        )
        response.raise_for_status()

        result = response.json()
        ai_text = result["candidates"][0]["content"]["parts"][0]["text"]

    except Exception as e:
        print("Erro Gemini:", e)
        ai_text = random.choice([
            "Meu verso é algoritmo, teu flow é repetido",
            "Repete a rima? Aqui não, batalha exige estilo",
            "Flow travado não passa pelo meu sistema",
        ])

    return JSONResponse({"ai_rhyme": ai_text})


@app.post("/save-score")
def save_score(nome: str, pontuacao: int):
    db = SessionLocal()
    record = Ranking(nome=nome, pontuacao=pontuacao)
    db.add(record)
    db.commit()
    db.close()
    return {"status": "ok"}
