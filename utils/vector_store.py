import os
import re
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

load_dotenv()

CHROMA_DB_PATH = "vector_store/chroma_index"
os.makedirs(CHROMA_DB_PATH, exist_ok=True)

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


def is_legal_question(question: str) -> bool:
    """Return True if the question is related to Indian law."""
    
    legal_words = [
        "law", "legal", "act", "section", "article", "rights", "crime","issue"
        "ipc", "crpc", "evidence", "constitution", "penalty", "punishment",
        "court", "judge", "petition", "bail", "fir", "warrant", "trial",
        "contract", "agreement", "liability", "negligence", "consumer",
        "property", "tenant", "defamation", "libel", "slander", "breach",
        "appeal", "offence", "offense", "criminal", "civil", "justice",
        "suit", "litigation", "statute","penalcode","jurisdiction","verdict", "hearing", "injunction", "subpoena",
        "testimony", "affidavit", "arrest", "custody", "parole", "probation", "manslaughter", "homicide", "theft", "robbery", "burglary",
        "fraud", "embezzlement", "bribery", "extortion", "cybercrime", "cyber security",
    ]

    q = question.lower()
    return any(word in q for word in legal_words)


def create_vector_store(pdf_path):
    """Reads PDF → splits → saves to Chroma DB"""
    try:
        loader = PyPDFLoader(pdf_path)
        pages = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        docs = splitter.split_documents(pages)

        vectordb = Chroma.from_documents(
            docs, embeddings, persist_directory=CHROMA_DB_PATH
        )
        vectordb.persist()

        return "PDF successfully embedded into vector DB."

    except Exception as e:
        return f"Error embedding PDF: {e}"


def hybrid_retrieval(question, vectordb):
    """Combines vector search + exact section match + keyword search"""
    
    retriever = vectordb.as_retriever(search_kwargs={"k": 5})
    
    try:
        vector_docs = retriever.invoke(question)
    except:
        vector_docs = []

    vector_context = "\n\n".join(doc.page_content for doc in vector_docs)

    section_pattern = r"(section|sec|s\.|article|art\.)\s*\d+"
    section_match = re.search(section_pattern, question.lower())

    section_number = None
    if section_match:
        section_number = re.findall(r"\d+", section_match.group())[0]

    all_docs = vectordb.get(include=["documents"])["documents"]

    keyword_hits = []
    q_words = question.lower().split()

    for doc in all_docs:
        d = doc.lower()

        if section_number and (
            f"section {section_number}" in d
            or f"sec {section_number}" in d
            or f"s.{section_number}" in d
            or f"article {section_number}" in d
        ):
            keyword_hits.append(doc)

        elif any(w in d for w in q_words):
            keyword_hits.append(doc)

    keyword_context = "\n\n".join(keyword_hits[:3])

    if keyword_context.strip():
        return keyword_context
    if vector_context.strip():
        return vector_context
    
    return ""


def query_vector_store(question):
    """Answer ALL legal questions (using DB if available, else pure AI)."""
    try:
        if not is_legal_question(question):
            return "I can only answer legal questions. Please ask something related to Indian law."

        vectordb = Chroma(
            persist_directory=CHROMA_DB_PATH,
            embedding_function=embeddings
        )
        context = hybrid_retrieval(question, vectordb)

        if not context.strip():
            context = "No relevant legal text found in database. Use general Indian legal knowledge."
        llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model="llama-3.1-8b-instant"
        )

        prompt = f"""
You are an expert AI Legal Assistant specializing in Indian Law.

RULES:
- ALWAYS answer legal questions.
- If context contains relevant law text, use it.
- If context is missing, answer using your general knowledge of Indian Law.
- Respond in 3–4 clear lines.
- Mention Act + Section when possible.
- If unsure, say: "The details may vary depending on the Act. Please verify."

Context:
{context}

Question:
{question}

Answer:
"""

        response = llm.invoke(prompt)

        return response.content if hasattr(response, "content") else str(response)

    except Exception as e:
        return f"Error: {e}"
