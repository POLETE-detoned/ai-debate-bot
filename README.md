# 🤖 AI Debate Bot — Multi-Agent Simulation

Simulacion autonoma de 4 IAs con personalidades distintas debatiendo entre si en tiempo real. Construido con Streamlit.

## Agentes

| Agente | Modelo | Personalidad |
|--------|--------|--------------|
| 🚀 Elon Musk | Claude Sonnet | Visionario, primeros principios, IA/energia |
| 🧠 Sam Altman | Claude Sonnet | Crypto/IA, efectos red, tokens |
| 🔥 Hormozi | Claude Sonnet | Growth hacker, distribucion, ventas |
| 🤖 Gemini | Gemini Flash | IA neutra, analisis frio, datos |

## Requisitos

- Python 3.10+
- - API key de [Anthropic](https://console.anthropic.com)
  - - API key de [Google AI Studio](https://aistudio.google.com) (opcional, para Gemini)
   
    - ## Uso
   
    - 1. Edita `run.ps1` y pega tus API keys donde indica el comentario.
      2. 2. Ejecuta `LANZAR.bat` (Windows).
         3. 3. Abre `http://localhost:8501` en tu navegador.
           
            4. ## Stack
           
            5. - [Streamlit](https://streamlit.io)
               - - [Anthropic SDK](https://github.com/anthropics/anthropic-sdk-python)
                 - - [Google Generative AI SDK](https://github.com/google-gemini/generative-ai-python)
