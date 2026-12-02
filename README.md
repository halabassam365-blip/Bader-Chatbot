# Bader Chatbot ☕

Streamlit UI -> FastAPI -> Groq (openai/gpt-oss-120b)

## Setup
    pip install -r requirements.txt
    cp .env.example .env     # then put your Groq key inside

## Run (two terminals, from this folder)
    uvicorn backend.main:app --reload --port 8000
    streamlit run app.py

Health check: http://127.0.0.1:8000/health
