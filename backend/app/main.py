from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.conteudo import router as conteudo_router
from app.conversa import router as conversa_router
from app.mensagem import router as mensagem_router
from app.chat import router as chat_router
from app.agendamento_routes import router as agendamento_router

app = FastAPI(title="Clinica IA - API")

# libera o front (React, que vai rodar em outra porta) pra acessar essa API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(conteudo_router)
app.include_router(conversa_router)
app.include_router(mensagem_router)
app.include_router(chat_router)
app.include_router(agendamento_router)


@app.get("/")
def raiz():
    return {"status": "API da clinica no ar"}