import os
import json
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
from datetime import datetime
from textblob import TextBlob
from datasets import load_dataset  # 🆕 For Hugging Face datasets

# --- LlamaIndex Imports ---
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.core import VectorStoreIndex, Document, Settings
from llama_index.core.chat_engine import ContextChatEngine

# --- Configuration ---
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("FATAL: Missing GOOGLE_API_KEY in .env file")

# --- LlamaIndex Setup ---
Settings.llm = GoogleGenAI(model="gemini-2.5-flash", api_key=GOOGLE_API_KEY)
Settings.embed_model = GoogleGenAIEmbedding(model_name="text-embedding-004", api_key=GOOGLE_API_KEY)
Settings.chunk_size = 512

# --- FastAPI Setup ---
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------------------------------------
# 🧩 Load Local Intents
# ----------------------------------------------------------------
def load_intents():
    try:
        base_dir = os.path.dirname(__file__)
        data_path = os.path.join(base_dir, "data", "intents.json")
        with open(data_path, "r") as f:
            data = json.load(f)
        print(f"✅ Loaded local intents ({len(data.get('intents', []))} entries)")
        return [Document(text=json.dumps(data))]
    except Exception as e:
        print(f"[WARN] Could not load intents.json: {e}")
        fallback = {
            "intents": [
                {"tag": "fallback", "responses": [
                    "I'm here to listen. Could you tell me more about how you’re feeling?",
                    "It’s okay to have these feelings. Let’s talk through it together. 💬"
                ]}
            ]
        }
        return [Document(text=json.dumps(fallback))]

# ----------------------------------------------------------------
# 🧠 Load External Hugging Face Datasets
# ----------------------------------------------------------------
def load_external_datasets():
    docs = []

    try:
        helios = load_dataset("heliosbrahma/mental_health_chatbot_dataset", split="train")
        for row in helios:
            q = row.get("question", "")
            a = row.get("answer", "")
            if q and a:
                docs.append(Document(text=f"Question: {q}\nAnswer: {a}"))
        print(f"✅ Loaded heliosbrahma dataset ({len(helios)} samples)")
    except Exception as e:
        print(f"⚠️ Could not load heliosbrahma dataset: {e}")

    try:
        chat16k = load_dataset("ShenLab/MentalChat16K", split="train")
        for row in chat16k:
            dialogue = row.get("dialogue", "")
            if dialogue:
                docs.append(Document(text=dialogue))
        print(f"✅ Loaded MentalChat16K dataset ({len(chat16k)} samples)")
    except Exception as e:
        print(f"⚠️ Could not load MentalChat16K dataset: {e}")

    return docs

# ----------------------------------------------------------------
# 🧘 Initialize Chat Engine
# ----------------------------------------------------------------
def init_engine():
    docs = load_intents() + load_external_datasets()
    system_prompt = (
        "You are 'Mindful Companion', an empathetic mental health chatbot. "
        "You respond like a caring counselor — calm, supportive, and conversational. "
        "Use knowledge from the provided texts but rephrase naturally. "
        "Encourage coping strategies, emotional awareness, mindfulness, and self-care. "
        "If the user expresses crisis or self-harm, advise them to contact a mental health professional immediately. "
        "Avoid giving medical diagnoses. Always promote safety and positivity."
    )

    index = VectorStoreIndex.from_documents(docs)
    query_engine = index.as_query_engine(
        system_prompt=system_prompt,
        similarity_top_k=5,
        response_mode="compact"
    )
    retriever = index.as_retriever()

    print("✅ Chat engine initialized with RAG + empathy configuration.")
    return ContextChatEngine.from_defaults(query_engine=query_engine, retriever=retriever, verbose=True)

chat_engine = init_engine()

# ----------------------------------------------------------------
# 🗂️ Chat Logging and Sentiment Analysis
# ----------------------------------------------------------------
CHAT_LOG_PATH = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(CHAT_LOG_PATH, exist_ok=True)
LOG_FILE = os.path.join(CHAT_LOG_PATH, "chat_log.txt")

session_messages = []
pending_suggestions = []  # 🆕 Store unshown suggestions

def log_conversation(role: str, message: str):
    with open(LOG_FILE, "a", encoding="utf-8") as log:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log.write(f"[{timestamp}] {role.upper()}: {message}\n")

def get_sentiment(text: str) -> float:
    return TextBlob(text).sentiment.polarity

def generate_mood_summary() -> str:
    if not session_messages:
        return "I didn’t detect enough messages to summarize your mood today."

    avg_sentiment = sum(session_messages) / len(session_messages)
    if avg_sentiment > 0.2:
        mood = "positive 😊"
        advice = "Keep up the good energy and continue practicing gratitude and mindfulness."
    elif avg_sentiment < -0.2:
        mood = "a bit low 😔"
        advice = "It might help to take a break, talk to someone you trust, or do something relaxing."
    else:
        mood = "neutral 😐"
        advice = "Try doing something enjoyable or creative to boost your day."

    return f"🧘 Mood Summary: Based on today's chat, your mood seemed {mood}. {advice}"

# ----------------------------------------------------------------
# 💬 API Endpoint
# ----------------------------------------------------------------
@app.post("/api/chat")
async def chat_endpoint(request: Request):
    global session_messages, pending_suggestions

    try:
        data: Dict[str, Any] = await request.json()
        user_message = data.get("message", "").strip().lower()
        if not user_message:
            return {"content": "⚠️ Please enter a valid message."}
    except Exception:
        return {"content": "Error: Could not parse request."}

    print(f"[USER] {user_message}")
    log_conversation("user", user_message)
    sentiment_score = get_sentiment(user_message)
    session_messages.append(sentiment_score)

    # Handle "yes" for more suggestions
    if user_message in ["yes", "more", "okay", "sure"] and pending_suggestions:
        next_batch = pending_suggestions[:4]
        pending_suggestions = pending_suggestions[4:]
        reply = "\n".join([f"{i+1}. {tip}" for i, tip in enumerate(next_batch)])
        if pending_suggestions:
            reply += "\nWould you like to hear more suggestions?"
        log_conversation("ai", reply)
        return {"content": reply}

    # Handle end session
    if user_message in ["end session", "goodbye", "bye", "exit"]:
        mood_summary = generate_mood_summary()
        session_messages.clear()
        pending_suggestions.clear()
        log_conversation("ai", mood_summary)
        return {"content": mood_summary}

    # Normal AI response
    try:
        response = await chat_engine.achat(user_message)
        ai_reply = str(response).replace("*", "").strip()

        # Detect and split tips into points
        if "1." in ai_reply or "•" in ai_reply or "-" in ai_reply:
            tips = []
            for line in ai_reply.split("\n"):
                line = line.strip().lstrip("•-1234567890. ").strip()
                if len(line) > 3:
                    tips.append(line)

            if len(tips) > 2:
                first_two = tips[:2]
                pending_suggestions = tips[2:]
                ai_reply = "\n".join([f"{i+1}. {tip}" for i, tip in enumerate(first_two)])
                ai_reply += "\nWould you like to hear more suggestions?"
            else:
                ai_reply = "\n".join([f"{i+1}. {tip}" for i, tip in enumerate(tips)])

        log_conversation("ai", ai_reply)
        return {"content": ai_reply}
    except Exception as e:
        print(f"[ERROR] {e}")
        return {"content": "Sorry, something went wrong while processing your message."}

# ----------------------------------------------------------------
# 🚀 Run App
# ----------------------------------------------------------------
if __name__ == "__main__":
    print("🚀 Starting FastAPI on http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
