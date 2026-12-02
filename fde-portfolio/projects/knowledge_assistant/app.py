import io, re
import streamlit as st
import requests

st.set_page_config(page_title="Enterprise Knowledge Assistant", page_icon="📚", layout="wide")
st.title("📚 Enterprise AI Knowledge Assistant")
st.caption("RAG demostrativo: recuperación de fragmentos con fuentes")

with st.sidebar:
    ollama_url = st.text_input("Ollama URL", "http://localhost:11434")
    model = st.text_input("Modelo", "llama3.2")
    use_ai = st.checkbox("Generar respuesta con Ollama", False)

def read_doc(file):
    raw = file.getvalue()
    if file.name.lower().endswith((".txt", ".md")):
        return raw.decode("utf-8", errors="ignore")
    if file.name.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader
            return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(raw)).pages)
        except Exception as exc:
            st.error(f"Error leyendo PDF: {exc}")
    return ""

def split_chunks(text, size=850, overlap=120):
    text = re.sub(r"\s+", " ", text).strip()
    return [text[i:i+size] for i in range(0, len(text), size-overlap) if text[i:i+size].strip()]

uploads = st.file_uploader("Añade documentación PDF, TXT o MD", type=["pdf","txt","md"], accept_multiple_files=True)
docs = [(f.name, chunk) for f in (uploads or []) for chunk in split_chunks(read_doc(f))]
if not docs:
    st.info("Carga documentos para empezar. Si activas Ollama, el contexto se envía al modelo local.")
    st.stop()

question = st.text_input("¿Qué quieres saber?")
if st.button("Buscar respuesta", type="primary", disabled=not question.strip()):
    terms = set(re.findall(r"\w+", question.lower()))
    ranked = []
    for name, chunk in docs:
        words = re.findall(r"\w+", chunk.lower())
        score = sum(1 for word in words if word in terms)
        if score:
            ranked.append((score, name, chunk))
    hits = sorted(ranked, reverse=True)[:4]
    if not hits:
        st.warning("No hay coincidencias claras. Prueba a reformular la pregunta.")
    else:
        context = "\n\n".join(f"[Fuente: {n}] {c}" for _,n,c in hits)
        if use_ai:
            prompt = ("Responde en español usando solo el contexto. Si no está la respuesta, indícalo. "
                      "Cita las fuentes.\n\nCONTEXTO:\n" + context + "\n\nPREGUNTA: " + question)
            try:
                response = requests.post(ollama_url.rstrip("/") + "/api/generate",
                    json={"model":model,"prompt":prompt,"stream":False}, timeout=120)
                response.raise_for_status()
                st.subheader("Respuesta")
                st.write(response.json().get("response",""))
            except Exception as exc:
                st.error(f"No se pudo conectar con Ollama: {exc}")
        st.subheader("Fragmentos fuente")
        for i, (_, name, chunk) in enumerate(hits, 1):
            with st.expander(f"{i}. {name}"):
                st.write(chunk)
