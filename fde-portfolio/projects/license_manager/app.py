import pandas as pd
import streamlit as st

st.set_page_config(page_title="Smart License Manager", page_icon="🧾", layout="wide")
st.title("🧾 Smart Microsoft License Manager")
st.caption("Demo con datos sintéticos · Revisión asistida de asignaciones y costes")

sample = pd.DataFrame([
    ["ana.garcia@example.com","Ventas","Microsoft 365 E3",5,36.00],
    ["luis.martin@example.com","Finanzas","Microsoft 365 E5",95,57.00],
    ["marta.lopez@example.com","IT","Microsoft 365 E3",2,36.00],
    ["pedro.sanchez@example.com","Operaciones","Microsoft 365 E1",130,10.50],
    ["lucia.ruiz@example.com","Ventas","Microsoft 365 E5",45,57.00],
    ["diego.fernandez@example.com","RRHH","Microsoft 365 E1",8,10.50],
], columns=["user_email","department","license","last_activity_days","monthly_cost_eur"])

with st.sidebar:
    st.header("Parámetros")
    inactive_days = st.slider("Inactiva a partir de (días)", 30, 180, 90, 15)
    review_days = st.slider("Umbral de revisión (días)", 15, 120, 60, 15)

uploaded = st.file_uploader("Carga un CSV de asignaciones", type=["csv"])
df = pd.read_csv(uploaded) if uploaded else sample.copy()
required = set(sample.columns)
missing = required - set(df.columns)
if missing:
    st.error("Faltan columnas: " + ", ".join(sorted(missing)))
    st.stop()

df["last_activity_days"] = pd.to_numeric(df["last_activity_days"], errors="coerce").fillna(0)
df["monthly_cost_eur"] = pd.to_numeric(df["monthly_cost_eur"], errors="coerce").fillna(0)
df["review_status"] = df["last_activity_days"].apply(
    lambda d: "Inactiva" if d >= inactive_days else ("Revisar" if d >= review_days else "Actividad reciente"))
inactive = df[df.review_status == "Inactiva"]
review = df[df.review_status == "Revisar"]
monthly_candidate = inactive["monthly_cost_eur"].sum()

a,b,c,d = st.columns(4)
a.metric("Usuarios analizados", len(df))
b.metric("Cuentas inactivas", len(inactive))
c.metric("Candidatas a revisión", len(review))
d.metric("Coste mensual candidato", f"{monthly_candidate:,.2f} €")

st.subheader("Asignaciones y señales")
st.dataframe(df, use_container_width=True, hide_index=True)
st.subheader("Coste mensual por departamento")
st.bar_chart(df.groupby("department")["monthly_cost_eur"].sum())
st.subheader("Recomendaciones")
if inactive.empty:
    st.success("No se han detectado cuentas que superen el umbral.")
else:
    st.warning("Validar con el responsable antes de modificar o retirar licencias.")
    for _, row in inactive.iterrows():
        st.write(f"- **{row.user_email}** · {row.license} · {int(row.last_activity_days)} días · {row.monthly_cost_eur:.2f} €/mes")
st.caption(f"Ahorro anual teórico máximo: {monthly_candidate*12:,.2f} €. No es ahorro confirmado.")
st.download_button("Descargar análisis CSV", df.to_csv(index=False).encode(), "license_review.csv", "text/csv")
st.download_button("Descargar plantilla CSV", sample.head(0).to_csv(index=False).encode(), "license_template.csv", "text/csv")
