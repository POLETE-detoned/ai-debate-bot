"""AI Debate Bot — simulación visual de 4 IAs debatiendo en tiempo real."""

from __future__ import annotations

import html

import streamlit as st

from agents import AGENTES, AGENTES_POR_ID, agente_disponible, responder

st.set_page_config(page_title="AI Debate Bot", page_icon="🎙️", layout="wide")

CSS = """
<style>
:root { color-scheme: dark; }
.stApp { background: radial-gradient(1200px 600px at 20% -10%, #16213e 0%, #0b0f1a 55%); }

.cabecera {
    text-align: center;
    padding: 1.4rem 1rem 1.1rem;
    border-radius: 18px;
    background: linear-gradient(120deg, rgba(29,155,240,.18), rgba(168,85,247,.18), rgba(249,115,22,.18));
    border: 1px solid rgba(255,255,255,.08);
    margin-bottom: 1.2rem;
}
.cabecera h1 {
    margin: 0;
    font-size: 2.1rem;
    background: linear-gradient(90deg, #1d9bf0, #a855f7, #f97316, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.cabecera p { margin: .35rem 0 0; color: #94a3b8; }

.burbuja {
    display: flex;
    gap: .8rem;
    margin: .9rem 0;
    animation: aparecer .35s ease-out;
}
@keyframes aparecer { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }

.avatar {
    flex: 0 0 48px;
    width: 48px; height: 48px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.5rem;
    box-shadow: 0 0 14px rgba(255,255,255,.12);
}
.contenido {
    flex: 1;
    border-radius: 14px;
    padding: .75rem 1rem .85rem;
    background: rgba(255,255,255,.04);
    border: 1px solid rgba(255,255,255,.08);
    border-left: 4px solid var(--color-agente);
}
.meta { display: flex; align-items: baseline; gap: .6rem; margin-bottom: .3rem; }
.nombre { font-weight: 700; color: var(--color-agente); }
.ronda {
    font-size: .7rem;
    color: #94a3b8;
    border: 1px solid rgba(255,255,255,.15);
    border-radius: 999px;
    padding: .05rem .55rem;
}
.texto { color: #e2e8f0; line-height: 1.55; white-space: pre-wrap; }
.cursor { animation: parpadeo 1s step-end infinite; }
@keyframes parpadeo { 50% { opacity: 0; } }

.tarjeta-agente {
    border-radius: 12px;
    padding: .55rem .8rem;
    margin: .35rem 0;
    color: #fff;
    font-weight: 600;
    display: flex; justify-content: space-between; align-items: center;
}
.barra-fondo {
    background: rgba(255,255,255,.08);
    border-radius: 999px;
    height: 10px;
    margin: .25rem 0 .7rem;
    overflow: hidden;
}
.barra-relleno { height: 100%; border-radius: 999px; transition: width .4s ease; }
.etiqueta-barra { display: flex; justify-content: space-between; font-size: .8rem; color: #cbd5e1; }
.vacio {
    text-align: center; color: #64748b; padding: 3rem 1rem;
    border: 1px dashed rgba(255,255,255,.15); border-radius: 14px;
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def _estado_inicial() -> None:
    st.session_state.setdefault("historial", [])  # [{agente_id, ronda, texto}]
    st.session_state.setdefault("cola", [])       # [(ronda, agente_id)] turnos pendientes
    st.session_state.setdefault("tema", "¿La IA creará más riqueza de la que destruirá?")


def _burbuja_html(agente_id: str, ronda: int, texto: str, escribiendo: bool = False) -> str:
    agente = AGENTES_POR_ID[agente_id]
    cursor = '<span class="cursor">▌</span>' if escribiendo else ""
    return (
        f'<div class="burbuja" style="--color-agente:{agente.color}">'
        f'<div class="avatar" style="background:{agente.gradiente}">{agente.emoji}</div>'
        f'<div class="contenido">'
        f'<div class="meta"><span class="nombre">{agente.nombre}</span>'
        f'<span class="ronda">Ronda {ronda}</span></div>'
        f'<div class="texto">{html.escape(texto)}{cursor}</div>'
        f"</div></div>"
    )


def _panel_estadisticas() -> None:
    historial = st.session_state.historial
    palabras_por_agente = {a.id: 0 for a in AGENTES}
    for mensaje in historial:
        palabras_por_agente[mensaje["agente_id"]] += len(mensaje["texto"].split())
    total_palabras = sum(palabras_por_agente.values())

    st.markdown("#### 📊 Estadísticas")
    col1, col2 = st.columns(2)
    col1.metric("Intervenciones", len(historial))
    col2.metric("Palabras", total_palabras)

    st.markdown("##### Participación")
    if total_palabras == 0:
        st.caption("Sin datos todavía: inicia el debate.")
        return
    for agente in AGENTES:
        palabras = palabras_por_agente[agente.id]
        porcentaje = 100 * palabras / total_palabras
        st.markdown(
            f'<div class="etiqueta-barra"><span>{agente.emoji} {agente.nombre}</span>'
            f"<span>{palabras} palabras · {porcentaje:.0f}%</span></div>"
            f'<div class="barra-fondo"><div class="barra-relleno" '
            f'style="width:{porcentaje:.0f}%;background:{agente.gradiente}"></div></div>',
            unsafe_allow_html=True,
        )


def _sidebar() -> None:
    with st.sidebar:
        st.markdown("## ⚙️ Configuración")
        st.session_state.tema = st.text_area(
            "Tema del debate", value=st.session_state.tema, height=80
        )
        rondas = st.slider("Rondas", min_value=1, max_value=10, value=3)

        st.markdown("## 🎭 Agentes")
        for agente in AGENTES:
            disponible = agente_disponible(agente)
            estado = "✅" if disponible else "🔒 sin API key"
            st.markdown(
                f'<div class="tarjeta-agente" style="background:{agente.gradiente}">'
                f"<span>{agente.emoji} {agente.nombre}</span><span>{estado}</span></div>",
                unsafe_allow_html=True,
            )

        st.divider()
        debate_en_curso = bool(st.session_state.cola)
        activos = [a for a in AGENTES if agente_disponible(a)]

        if st.button(
            "🎬 Iniciar debate",
            type="primary",
            use_container_width=True,
            disabled=debate_en_curso or not activos,
        ):
            st.session_state.historial = []
            st.session_state.cola = [
                (ronda, agente.id)
                for ronda in range(1, rondas + 1)
                for agente in activos
            ]
            st.rerun()

        if st.button("⏹️ Detener", use_container_width=True, disabled=not debate_en_curso):
            st.session_state.cola = []
            st.rerun()

        if st.button(
            "🗑️ Limpiar",
            use_container_width=True,
            disabled=debate_en_curso or not st.session_state.historial,
        ):
            st.session_state.historial = []
            st.rerun()

        if not activos:
            st.warning("Configura ANTHROPIC_API_KEY en run.ps1 para activar los agentes.")


def _siguiente_turno() -> None:
    """Genera en streaming la intervención del siguiente agente en la cola."""
    ronda, agente_id = st.session_state.cola[0]
    agente = AGENTES_POR_ID[agente_id]
    hueco = st.empty()
    texto = ""
    try:
        for fragmento in responder(agente, st.session_state.tema, st.session_state.historial):
            texto += fragmento
            hueco.markdown(_burbuja_html(agente_id, ronda, texto, escribiendo=True),
                           unsafe_allow_html=True)
    except Exception as error:  # noqa: BLE001 — cualquier fallo de API detiene el debate con aviso
        st.session_state.cola = []
        st.error(f"Error generando la respuesta de {agente.nombre}: {error}")
        return
    hueco.markdown(_burbuja_html(agente_id, ronda, texto), unsafe_allow_html=True)
    st.session_state.historial.append({"agente_id": agente_id, "ronda": ronda, "texto": texto})
    st.session_state.cola.pop(0)
    st.rerun()


def main() -> None:
    _estado_inicial()
    _sidebar()

    st.markdown(
        '<div class="cabecera"><h1>🎙️ AI Debate Bot</h1>'
        "<p>4 inteligencias artificiales · personalidades distintas · debate en tiempo real</p></div>",
        unsafe_allow_html=True,
    )

    col_debate, col_stats = st.columns([2.4, 1], gap="large")

    with col_stats:
        _panel_estadisticas()
        if st.session_state.cola:
            total = len(st.session_state.cola) + len(st.session_state.historial)
            st.progress(len(st.session_state.historial) / total,
                        text=f"Turno {len(st.session_state.historial) + 1} de {total}")

    with col_debate:
        st.markdown(f"#### 💬 Debate: *{st.session_state.tema}*")
        if not st.session_state.historial and not st.session_state.cola:
            st.markdown(
                '<div class="vacio">El escenario está vacío.<br>'
                "Elige un tema y pulsa <b>🎬 Iniciar debate</b>.</div>",
                unsafe_allow_html=True,
            )
        for mensaje in st.session_state.historial:
            st.markdown(
                _burbuja_html(mensaje["agente_id"], mensaje["ronda"], mensaje["texto"]),
                unsafe_allow_html=True,
            )
        if st.session_state.cola:
            _siguiente_turno()


main()
