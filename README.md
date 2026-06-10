# 🎙️ AI Debate Bot — Multi-Agent Simulation

Simulación autónoma de 4 IAs con personalidades distintas debatiendo entre sí en tiempo real, con interfaz visual: burbujas de chat animadas por agente, texto en streaming, barras de participación y estadísticas en vivo. Construido con Streamlit.

## Agentes

| Agente | Modelo | Personalidad |
|--------|--------|--------------|
| 🚀 Elon Musk | Claude Sonnet | Visionario, primeros principios, IA/energía |
| 🧠 Sam Altman | Claude Sonnet | Crypto/IA, efectos red, tokens |
| 🔥 Hormozi | Claude Sonnet | Growth hacker, distribución, ventas |
| 🤖 Gemini | Gemini Flash | IA neutra, análisis frío, datos |

## Requisitos

- Python 3.10+
- API key de [Anthropic](https://console.anthropic.com)
- API key de [Google AI Studio](https://aistudio.google.com) (opcional, para Gemini)

## Uso

1. Edita `run.ps1` y pega tus API keys donde indica el comentario.
2. Ejecuta `LANZAR.bat` (Windows).
3. Abre `http://localhost:8501` en tu navegador.

En Linux/macOS:

```bash
export ANTHROPIC_API_KEY="tu-api-key"
export GOOGLE_API_KEY="tu-api-key"   # opcional
pip install -r requirements.txt
streamlit run app.py
```

## Características visuales

- 💬 Burbujas de chat con avatar, color y degradado propios de cada agente
- ⌨️ Respuestas en streaming con cursor parpadeante (efecto "escribiendo")
- 📊 Panel de estadísticas: intervenciones, palabras y barras de participación por agente
- 🎬 Controles de debate: tema personalizable, número de rondas, detener y limpiar
- 🔒 Indicador de disponibilidad de cada agente según sus API keys

## Stack

- [Streamlit](https://streamlit.io)
- [Anthropic SDK](https://github.com/anthropics/anthropic-sdk-python)
- [Google Generative AI SDK](https://github.com/google-gemini/generative-ai-python)
