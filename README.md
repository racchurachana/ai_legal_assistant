# ai_legal_assistant

An AI-powered Legal Assistant built using **Django**, **LangChain**, **Google Gemini API**, and **FAISS Vector Database**. The application helps users understand legal documents by providing accurate, context-aware answers through Retrieval-Augmented Generation (RAG).

---

##  Project Overview

The AI Legal Assistant simplifies legal document analysis by allowing users to upload legal documents and ask questions in natural language. Instead of searching through lengthy legal files manually, users receive relevant answers generated from the uploaded documents.

The project combines Large Language Models (LLMs) with semantic search to improve response accuracy.

---

##  Features

- User Registration and Login
- Upload Legal PDF Documents
- AI-powered Question Answering
- Retrieval-Augmented Generation (RAG)
- Semantic Search using FAISS
- Google Gemini API Integration
- Context-aware Responses
- Secure Authentication
- Clean and Responsive User Interface

---

##  Tech Stack

### Frontend
- HTML
- CSS
- JavaScript
- Bootstrap

### Backend
- Python
- Django

### AI Technologies
- LangChain
- Google Gemini API
- FAISS Vector Database
- HuggingFace Embeddings

### Database
- SQLite

---

## 📂 Project Structure

```
ai_legal_assistant/
│
├── chatbot/
├── legal_assistant/
├── templates/
├── static/
├── media/
├── db.sqlite3
├── manage.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Clone Repository

```
git clone https://github.com/racchurachana/ai_legal_assistant.git
```

### 2. Navigate to Project

```
cd ai_legal_assistant
```

### 3. Create Virtual Environment

```
python -m venv venv
```

### 4. Activate Environment

Windows

```
venv\Scripts\activate
```

Linux / Mac

```
source venv/bin/activate
```

### 5. Install Dependencies

```
pip install -r requirements.txt
```

### 6. Add Environment Variables

Create a `.env` file.

```
GEMINI_API_KEY=your_api_key
```

### 7. Apply Migrations

```
python manage.py migrate
```

### 8. Run Server

```
python manage.py runserver
```

Open your browser:

```
http://127.0.0.1:8000/
```

## Built by

**Rachana H B**
