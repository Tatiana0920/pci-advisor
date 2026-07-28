import streamlit as st
from groq import Groq
import os
import pickle
from pathlib import Path
from utils.pdf_processor import procesar_pdf, buscar_chunks_relevantes

# ── Configuración de la página ──────────────────────────────────────────────
st.set_page_config(
    page_title="PCI Advisor",
    page_icon="🛡️",
    layout="centered"
)

# ── API Key ──────────────────────────────────────────────────────────────────
cliente = Groq(api_key=st.secrets["GROQ_API_KEY"])

# ── Cargar o procesar el PDF ─────────────────────────────────────────────────
CHUNKS_PATH = Path("data/chunks.pkl")
PDF_PATH    = Path("data/PCI-DSS-v4_0_1.pdf")

@st.cache_resource(show_spinner="Procesando el estándar PCI DSS...")
def cargar_chunks():
    if CHUNKS_PATH.exists():
        with open(CHUNKS_PATH, "rb") as f:
            return pickle.load(f)
    if not PDF_PATH.exists():
        st.error("No se encontró el archivo data/PCI-DSS-v4_0_1.pdf")
        st.stop()
    chunks = procesar_pdf(str(PDF_PATH))
    CHUNKS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CHUNKS_PATH, "wb") as f:
        pickle.dump(chunks, f)
    return chunks

chunks = cargar_chunks()

# ── Interfaz ─────────────────────────────────────────────────────────────────
st.title("🛡️ PCI Advisor")
st.caption("¿En qué puedo ayudarte hoy?")

# Historial de conversación
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Input del usuario
if pregunta := st.chat_input("Ej: ¿Qué requisitos tiene el PCI DSS para contraseñas?"):

    # Mostrar pregunta
    st.session_state.mensajes.append({"role": "user", "content": pregunta})
    with st.chat_message("user"):
        st.write(pregunta)

    # Buscar chunks relevantes
    contexto = buscar_chunks_relevantes(pregunta, chunks, top_k=3)

    # Construir prompt
    prompt = f"""Eres un experto en el estándar PCI DSS v4.0.1. 
Responde la pregunta del usuario basándote ÚNICAMENTE en el contexto proporcionado.
Si la respuesta no está en el contexto, indícalo claramente.
Responde siempre en español, de forma clara y estructurada.

CONTEXTO DEL DOCUMENTO:
{contexto}

PREGUNTA:
{pregunta}

RESPUESTA:"""

    # Llamar a Groq
    with st.chat_message("assistant"):
            with st.spinner("Consultando el estándar..."):
                respuesta = cliente.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": prompt}]
                )
                texto = respuesta.choices[0].message.content
                st.write(texto)
                st.session_state.mensajes.append({"role": "assistant", "content": texto})

# ── Sidebar con info ──────────────────────────────────────────────────────────
with st.sidebar:
    st.header("ℹ️ Acerca del agente")
    st.write(f"**Documento:** PCI DSS v4.0.1")
    st.write("Consulta requisitos, controles y definiciones del estándar PCI DSS v4.0.1 directamente desde el documento oficial de PCI SSC.")
    st.divider()
    st.write("**Consultas sugeridas**")
    ejemplos = [
        "¿Qué es PCI DSS?",
        "¿Cuáles son los 12 requisitos principales?",
        "¿Qué requisitos hay para contraseñas?",
        "¿Cómo se protegen los datos del titular de la tarjeta?",
        "¿Qué es un QSA?",
    ]
    for ej in ejemplos:
        if st.button(ej, use_container_width=True):
            st.session_state.mensajes.append({"role": "user", "content": ej})
            st.rerun()

    st.divider()
    if st.button("🗑️ Limpiar conversación", use_container_width=True):
        st.session_state.mensajes = []
        st.rerun()
