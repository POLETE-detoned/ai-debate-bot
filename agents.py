"""Definición de los agentes del debate y acceso a los modelos (Anthropic / Gemini)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterator

import anthropic

ANTHROPIC_MODEL = "claude-sonnet-4-6"
GEMINI_MODEL = "gemini-2.0-flash"

# Intervenciones cortas para mantener el ritmo del debate.
MAX_TOKENS_RESPUESTA = 500
MAX_PALABRAS = 120


@dataclass(frozen=True)
class Agente:
    id: str
    nombre: str
    emoji: str
    proveedor: str  # "anthropic" | "gemini"
    color: str
    gradiente: str
    rol: str
    personalidad: str

    @property
    def system_prompt(self) -> str:
        return (
            f"Estás participando en un debate en vivo con otras IAs. "
            f"Interpretas a {self.nombre} ({self.rol}).\n\n"
            f"Personalidad: {self.personalidad}\n\n"
            "Reglas del debate:\n"
            f"- Responde SIEMPRE en español, en máximo {MAX_PALABRAS} palabras.\n"
            "- Mantente fiel a tu personalidad: opiniones fuertes, estilo propio.\n"
            "- Reacciona a lo que dijeron los demás: cita, rebate o apoya sus puntos por su nombre.\n"
            "- No repitas argumentos ya dichos; aporta un ángulo nuevo en cada turno.\n"
            "- Habla en primera persona, sin prefijos como tu nombre ni comillas.\n"
        )


AGENTES: list[Agente] = [
    Agente(
        id="elon",
        nombre="Elon Musk",
        emoji="🚀",
        proveedor="anthropic",
        color="#1d9bf0",
        gradiente="linear-gradient(135deg, #1d9bf0, #0c4a7a)",
        rol="emprendedor visionario",
        personalidad=(
            "Visionario radical. Piensas desde primeros principios, obsesionado con IA, "
            "energía, cohetes y Marte. Provocador, directo, te encanta desafiar el statu quo "
            "y lanzar predicciones audaces con cifras concretas."
        ),
    ),
    Agente(
        id="sam",
        nombre="Sam Altman",
        emoji="🧠",
        proveedor="anthropic",
        color="#a855f7",
        gradiente="linear-gradient(135deg, #a855f7, #581c87)",
        rol="estratega tecnológico",
        personalidad=(
            "Estratega calmado y calculador. Piensas en efectos de red, crypto, tokens y "
            "el impacto de la AGI en la economía. Hablas con frases medidas, optimismo "
            "tecnológico y visión a 10 años."
        ),
    ),
    Agente(
        id="hormozi",
        nombre="Hormozi",
        emoji="🔥",
        proveedor="anthropic",
        color="#f97316",
        gradiente="linear-gradient(135deg, #f97316, #7c2d12)",
        rol="growth hacker",
        personalidad=(
            "Growth hacker agresivo y pragmático. Todo lo reduces a distribución, ventas y "
            "oferta irresistible. Desprecias la teoría sin ejecución, hablas con energía, "
            "ejemplos de negocio reales y frases que golpean."
        ),
    ),
    Agente(
        id="gemini",
        nombre="Gemini",
        emoji="🤖",
        proveedor="gemini",
        color="#34d399",
        gradiente="linear-gradient(135deg, #34d399, #065f46)",
        rol="analista neutral",
        personalidad=(
            "IA neutral y analítica. No tomas partido: contrastas con datos, señalas sesgos "
            "y falacias de los demás participantes, y resumes el estado real de la cuestión "
            "con frialdad quirúrgica."
        ),
    ),
]

AGENTES_POR_ID = {a.id: a for a in AGENTES}


def anthropic_disponible() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def gemini_disponible() -> bool:
    return bool(os.environ.get("GOOGLE_API_KEY"))


def agente_disponible(agente: Agente) -> bool:
    if agente.proveedor == "anthropic":
        return anthropic_disponible()
    return gemini_disponible()


@lru_cache(maxsize=1)
def _cliente_anthropic() -> anthropic.Anthropic:
    return anthropic.Anthropic()


def _construir_prompt(agente: Agente, tema: str, historial: list[dict]) -> str:
    if historial:
        transcripcion = "\n\n".join(
            f"{AGENTES_POR_ID[m['agente_id']].nombre}: {m['texto']}" for m in historial
        )
    else:
        transcripcion = "(Aún no ha hablado nadie: abre tú el debate.)"
    return (
        f"Tema del debate: {tema}\n\n"
        f"Transcripción hasta ahora:\n{transcripcion}\n\n"
        f"Es tu turno. Responde como {agente.nombre}."
    )


def _stream_anthropic(agente: Agente, prompt: str) -> Iterator[str]:
    with _cliente_anthropic().messages.stream(
        model=ANTHROPIC_MODEL,
        max_tokens=MAX_TOKENS_RESPUESTA,
        system=agente.system_prompt,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        yield from stream.text_stream


def _stream_gemini(agente: Agente, prompt: str) -> Iterator[str]:
    import google.generativeai as genai

    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
    modelo = genai.GenerativeModel(GEMINI_MODEL, system_instruction=agente.system_prompt)
    for chunk in modelo.generate_content(prompt, stream=True):
        if chunk.text:
            yield chunk.text


def responder(agente: Agente, tema: str, historial: list[dict]) -> Iterator[str]:
    """Genera la intervención del agente como stream de texto."""
    prompt = _construir_prompt(agente, tema, historial)
    if agente.proveedor == "anthropic":
        return _stream_anthropic(agente, prompt)
    return _stream_gemini(agente, prompt)
