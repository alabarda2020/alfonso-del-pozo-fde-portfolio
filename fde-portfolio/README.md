# Forward Deployed Engineering Portfolio

Cuatro MVPs demostrativos, ejecutables localmente y basados en datos ficticios:

1. **Smart Microsoft License Manager** — análisis de asignaciones, inactividad y coste.
2. **Enterprise AI Knowledge Assistant** — búsqueda documental tipo RAG con Ollama opcional.
3. **AI Service Creation Automation** — generación estructurada de fichas de servicio.
4. **Enterprise Integration Hub** — API REST, normalización, control de duplicados y dashboard.

## Requisitos
Python 3.10+. Los modelos de IA son opcionales; sin Ollama, las aplicaciones siguen funcionando en modo demo.

## Instalación
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecutar las aplicaciones
```bash
streamlit run projects/license_manager/app.py
streamlit run projects/knowledge_assistant/app.py
streamlit run projects/service_creator/app.py
```

Para Integration Hub, abre dos terminales:
```bash
uvicorn projects.integration_hub.api:app --reload
streamlit run projects/integration_hub/dashboard.py
```
API docs: http://127.0.0.1:8000/docs

## IA local opcional
Instala Ollama desde https://ollama.com y descarga un modelo, por ejemplo `ollama pull llama3.2`.
En las aplicaciones correspondientes, activa Ollama e indica el modelo.

## Portfolio web
Abre `portfolio/index.html`. Sustituye `TU_EMAIL`, `TU_USUARIO` y `TU_PERFIL` por tus datos. Puedes publicar la carpeta `portfolio` con GitHub Pages.

## Importante
Son prototipos de portfolio, no integraciones productivas. No se conectan a Microsoft 365 ni a sistemas de Telefónica Tech. Utilizan datos sintéticos y costes ilustrativos. Antes de producción harían falta autenticación, autorización, gestión de secretos, pruebas, logging centralizado, controles de privacidad y revisión de seguridad.
