import json
import requests
import streamlit as st

st.set_page_config(page_title="AI Service Creator", page_icon="🧠", layout="wide")
st.title("🧠 AI Service Creation Automation")
st.caption("Transforma una idea en una ficha de servicio estructurada")

with st.sidebar:
    ollama_url = st.text_input("Ollama URL", "http://localhost:11434")
    model = st.text_input("Modelo", "llama3.2")
    use_ai = st.checkbox("Usar Ollama", False)

idea = st.text_area("Describe la idea o necesidad", placeholder="Ej. Automatizar la incorporación de empleados...")
industry = st.text_input("Sector / contexto", "Servicios tecnológicos B2B")
audience = st.text_input("Usuario objetivo", "Equipos de operaciones y TI")
constraints = st.text_area("Restricciones", "Presupuesto reducido; proteger datos; integrar sistemas existentes")

def template():
    return {
      "resumen": f"Servicio para abordar: {idea}",
      "problema": "Proceso manual o fragmentado que consume tiempo y genera errores.",
      "usuarios_objetivo": audience,
      "propuesta_valor": "Reducir tareas repetitivas, mejorar trazabilidad y acelerar tiempos de respuesta.",
      "mvp": ["Mapear el proceso actual","Automatizar un caso de uso acotado","Añadir seguimiento y registro de errores","Validar con usuarios piloto"],
      "arquitectura": ["Interfaz de solicitud","API o capa de integración","Motor de reglas y automatización","Repositorio de datos y auditoría"],
      "riesgos": ["Calidad y disponibilidad de datos","Permisos e identidad","Dependencias externas","Adopción por usuarios"],
      "metricas": ["Tiempo medio de ciclo","Porcentaje de tareas automatizadas","Tasa de error","Satisfacción de usuario"],
      "supuestos": [constraints, "Contexto: " + industry]
    }

if st.button("Generar ficha de servicio", type="primary", disabled=not idea.strip()):
    result = None
    if use_ai:
        prompt = ("Devuelve SOLO JSON válido en español con claves resumen, problema, usuarios_objetivo, "
          "propuesta_valor, mvp (lista), arquitectura (lista), riesgos (lista), metricas (lista), supuestos (lista). "
          "No inventes investigación externa; declara supuestos.\n"
          f"Idea: {idea}\nSector: {industry}\nUsuarios: {audience}\nRestricciones: {constraints}")
        try:
            r = requests.post(ollama_url.rstrip("/") + "/api/generate",
              json={"model":model,"prompt":prompt,"stream":False,"format":"json"}, timeout=180)
            r.raise_for_status()
            result = json.loads(r.json().get("response","{}"))
        except Exception as exc:
            st.warning(f"Ollama no disponible; se usa plantilla: {exc}")
    st.session_state["result"] = result or template()

if "result" in st.session_state:
    result = st.session_state["result"]
    st.subheader(result.get("resumen","Ficha de servicio"))
    for key, label in [("problema","Problema"),("usuarios_objetivo","Usuarios objetivo"),("propuesta_valor","Propuesta de valor")]:
        st.markdown("### " + label)
        st.write(result.get(key,""))
    for key, label in [("mvp","Alcance del MVP"),("arquitectura","Arquitectura"),("riesgos","Riesgos"),("metricas","Métricas"),("supuestos","Supuestos")]:
        st.markdown("### " + label)
        for item in result.get(key, []):
            st.write("- " + item)
    md = "# Ficha de servicio\n\n" + "\n\n".join(
        "## " + k.replace("_"," ").title() + "\n" + ("\n".join("- " + x for x in v) if isinstance(v,list) else str(v))
        for k,v in result.items())
    st.download_button("Descargar Markdown", md.encode(), "service-brief.md", "text/markdown")
    st.download_button("Descargar JSON", json.dumps(result,ensure_ascii=False,indent=2).encode(), "service-brief.json", "application/json")
