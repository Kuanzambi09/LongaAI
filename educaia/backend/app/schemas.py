"""Modelos de entrada da API."""
from typing import Optional

from pydantic import BaseModel, Field


class EntrarIn(BaseModel):
    nome: str = Field(default="", max_length=80)
    demo: bool = False


class NotaIn(BaseModel):
    disciplina: str = Field(max_length=80)
    valor: float


class NotasIn(BaseModel):
    notas: list[NotaIn] = Field(max_length=30)


class RespostaIn(BaseModel):
    codigo: str = Field(max_length=10)
    valor: int


class RespostasIn(BaseModel):
    respostas: list[RespostaIn] = Field(max_length=40)


class NomeIn(BaseModel):
    nome: str = Field(max_length=80)


class FeedbackIn(BaseModel):
    utilidade: int = Field(ge=1, le=5)
    clareza: int = Field(ge=1, le=5)
    comentario: Optional[str] = Field(default=None, max_length=500)


class PerguntaIn(BaseModel):
    pergunta: str = Field(min_length=2, max_length=300)
    curso_id: Optional[str] = Field(default=None, max_length=60)
