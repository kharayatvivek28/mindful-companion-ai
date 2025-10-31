# 🧘 Mindful Companion AI: An Empathetic Mental Health Chatbot

> **An intelligent, empathetic conversational agent designed to provide mental wellness support through calm, context-aware, and emotionally sensitive dialogue.**

The Mindful Companion AI is not a replacement for professional therapy but serves as a **digital wellness assistant**. It assists users experiencing stress, anxiety, loneliness, or other emotional challenges by offering coping strategies, self-care guidance, and positive reinforcement.

## ✨ Features & Capabilities

The prototype demonstrates several advanced features combining LLMs with structured conversational logic:

- **Retrieval-Augmented Generation (RAG) Enhancement:** Combines knowledge from local intents and verified external mental health datasets (Hugging Face) to ground responses in real mental health data and improve factual consistency.
- **Core LLM:** Leverages **Google Gemini 2.5 Flash** (via LlamaIndex) as the core model for generating natural, empathetic, and contextual responses.
- **Sentiment & Mood Summary Layer:** Every user message is analyzed via **TextBlob** to track emotional polarity. At the session end ("end session"), the chatbot provides a summary of the mood observed during the chat with tailored advice.
- **Progressive Suggestion Logic:** The AI delivers a maximum of **two actionable points** at once, then prompts the user ("Would you like to hear more suggestions?") to make the conversation interactive and less overwhelming.
- **Session Logging:** Each chat interaction (user + AI) is saved into a **`chat_log.txt`** file with timestamps for analysis and research tracking.
- **Empathy-First Frontend:** A clean, responsive UI built with **React and Tailwind CSS**, featuring soft gradient backgrounds, rounded bubbles, and calm colors to promote psychological comfort.

## ⚙️ Technical Stack

The project integrates a Python backend with a modern JavaScript frontend for a seamless user experience.

| Layer                  | Technology                                                    | Purpose                                                                     |
| :--------------------- | :------------------------------------------------------------ | :-------------------------------------------------------------------------- |
| **LLM**                | **Google Gemini 2.5 Flash**                                   | Core model for generating natural empathetic dialogue.                      |
| **AI Framework**       | LlamaIndex                                                    | Sets up the **RAG pipeline** for contextual retrieval.                      |
| **Embeddings**         | Google GenAI Embedding (`text-embedding-004`)                 | Converts text and knowledge base into vector form for contextual retrieval. |
| **Backend (API)**      | **FastAPI (Python)**                                          | Handles chat requests, sentiment tracking, and LLM orchestration.           |
| **Sentiment Analysis** | TextBlob                                                      | Determines the emotional polarity of user input for mood summary.           |
| **Frontend (UI)**      | **React.js (Vite)**, **Tailwind CSS**                         | Modern, responsive chat interface with empathy-focused design.              |
| **Knowledge Base**     | Hugging Face Datasets (`MentalChat16K`), local `intents.json` | Provides mental health Q&A and dialogues to ground responses.               |

## 🧠 AI Workflow: RAG Pipeline Overview

1.  **Data Preparation:** Domain-specific datasets from Hugging Face are dynamically fetched and combined with the local knowledge base (`intents.json`).
2.  **Embedding & Indexing:** All data is embedded using **Google GenAI Embedding** to form a vector index, enabling semantic retrieval.
3.  **Query Flow:** The user's message is embedded, similar mental health texts are retrieved, and these contexts are passed to the **Gemini LLM** to generate an empathetic, contextual reply.
4.  **Response Structuring:** AI responses are formatted into **points (max 2 at once)**, followed by a prompt to continue.

## ⚠️ Safety & Ethical Design

- **Not a Medical Advisor:** The chatbot is explicitly designed **not to replace professional therapy** — it always instructs users in crisis to seek **professional help**.
- **Ethical Prompt Grounding:** Built-in ethical prompt grounding ensures safe, non-diagnostic responses.
- **Data Privacy:** Data privacy is maintained through local-only storage and `.env`-protected API key access.

## 🚀 Getting Started

### Prerequisites

You need to obtain a **Gemini API Key** to run the backend.

### Project Structure

### Project Execution

Create a file named **`.env`** in the **`backend/`** directory and add your API key:

```bash
GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

### Navigate to the backend directory

```bash
cd backend
```

### Install Python dependencies

```bash
pip install -r requirements.txt
```

### Run the FastAPI server

```bash
python main.py
```

### Server starts at: [http://127.0.0.1:8000](http://127.0.0.1:8000)

### Navigate to the frontend directory

```bash
cd ../frontend
```

### Install Node dependencies

```bash
npm install
```

### Start the React development server

```bash
npm run dev
```

### Frontend served at: [http://127.0.0.1:5173](http://127.0.0.1:5173)

You can now start a conversation through the React interface! To receive your mood summary, simply type "end session".

## 🔭 Future Enhancements

The following features are planned for future development:

- Add an advanced **emotion classification model** (e.g., DistilBERT or RoBERTa fine-tuned on emotion datasets).
- Introduce **user authentication** and a dedicated **session history UI**.
- Implement **voice-based interaction** using Web Speech API.
- Fine-tune the Gemini model or LlamaIndex pipeline on **custom mental health corpora** for enhanced personalization.
