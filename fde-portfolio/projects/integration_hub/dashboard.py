import json
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Integration Hub", page_icon="🔌", layout="wide")
st.title("🔌 Enterprise Integration Hub")
st.caption("Envía eventos de prueba y observa el registro de integraciones")
api = st.sidebar.text_input("API base URL", "http://127.0.0.1:8000")
st.sidebar.info("Arranca la API: uvicorn projects.integration_hub.api:app --reload")
try:
    health = requests.get(api + "/health", timeout=3)
    st.metric("Estado API", health.json().get("status","unknown"))
except Exception:
    st.error("No se puede conectar. Arranca la API en otra terminal.")
    st.stop()

with st.form("event_form"):
    external_id = st.text_input("ID externo", "demo-001")
    source = st.text_input("Sistema origen", "HR-demo")
    event_type = st.text_input("Tipo de evento", "employee.created")
    email = st.text_input("Email", "persona@example.com")
    department = st.text_input("Departamento", "Operaciones")
    payload = st.text_area("Payload JSON", '{"role":"analyst","location":"Madrid"}')
    submitted = st.form_submit_button("Enviar evento")
if submitted:
    try:
        body = {"external_id":external_id,"source":source,"event_type":event_type,
                "email":email or None,"department":department or None,"payload":json.loads(payload)}
        response = requests.post(api + "/events", json=body, timeout=10)
        if response.ok:
            st.success(response.json())
        else:
            st.error(response.text)
    except Exception as exc:
        st.error(f"Error: {exc}")

st.subheader("Eventos recibidos")
try:
    data = requests.get(api + "/events", timeout=5).json()
    st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
except Exception as exc:
    st.warning(str(exc))
