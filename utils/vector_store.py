# utils/vector_store.py
import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq
from langchain_openai import OpenAIEmbeddings  # temporary lightweight embedder (free tier usable)
from dotenv import load_dotenv

load_dotenv()

# Use environment variables
CHROMA_DB_PATH = os.path.join("vector_store", "chroma_index")
os.makedirs(CHROMA_DB_PATH, exist_ok=True)

# ✅ You can replace this with Groq-compatible embeddings once available
embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("GROQ_API_KEY"))

def create_vector_store(pdf_path):
    """Load and embed PDF into Chroma vector database."""
    try:
        loader = PyPDFLoader(pdf_path)
        pages = loader.load()
        print(f"✅ Loaded {len(pages)} pages from {os.path.basename(pdf_path)}")

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        docs = splitter.split_documents(pages)

        vectordb = Chroma.from_documents(docs, embeddings, persist_directory=CHROMA_DB_PATH)
        vectordb.persist()

        return f"✅ Successfully embedded {os.path.basename(pdf_path)} into Chroma DB"

    except Exception as e:
        return f"❌ Error embedding {pdf_path}: {e}"


def query_vector_store(question):
    """Query the stored vector database and get an AI-generated response using Groq."""
    try:
        legal_keywords = [
            "law", "legal", "right", "rights", "act", "section", "penalty",
            "article", "court", "case", "crime", "justice", "constitution",
            "rule", "punishment", "IPC", "CrPC", "evidence", "petition",
            "contract", "agreement", "human rights", "legal advice" , "statute"
        ]

        # Check if any legal keyword is present in user question
        if not any(word.lower() in question.lower() for word in legal_keywords):
            return "⚖️ Please ask only legal-related questions."

        
        vectordb = Chroma(persist_directory=CHROMA_DB_PATH, embedding_function=embeddings)
        retriever = vectordb.as_retriever(search_kwargs={"k": 4})
        docs = retriever.invoke(question)

        context = "\n\n".join([doc.page_content for doc in docs])
        if not context.strip():
            return "No relevant legal information found for this query."

        llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model="llama-3.1-8b-instant",
        )

        prompt = f"""
        You are a professional legal AI assistant.
        Answer concisely and clearly using the context below.
        If the context doesn’t have relevant data, say so.

        Context:
        {context}

        Question:
        {question}
        """

        response = llm.invoke(prompt)
        return response.content if hasattr(response, "content") else str(response)

    except Exception as e:
        return f"❌ Query error: {e}"

