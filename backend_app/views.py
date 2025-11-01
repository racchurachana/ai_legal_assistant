from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import User, ChatSession, ChatMessage
from utils.vector_store import query_vector_store
import datetime


# ✅ Serve the AI assistant frontend
def ai_frontend(request):
    return render(request, 'aifrontend.html')


# ✅ Handle user questions and responses from Groq + Chroma
@csrf_exempt
def ask_ai(request):
    if request.method == 'POST':
        question = request.POST.get('question', '').strip()
        username = request.POST.get('username', 'guest').strip()

        if not question:
            return JsonResponse({'error': 'No question provided'}, status=400)

        # ✅ Create or fetch user
        user, _ = User.objects.get_or_create(
            username=username,
            defaults={'email': f'{username}@example.com', 'password': 'defaultpassword'}
        )

        # ✅ Get or create an active chat session
        session, _ = ChatSession.objects.get_or_create(user=user, ended_at=None)

        # ✅ Log user's message
        ChatMessage.objects.create(session=session, sender='user', message_text=question)

        try:
            # ✅ Use Groq + Chroma for semantic legal Q&A
            answer = query_vector_store(question)

            if not answer or answer.strip() == "":
                answer = "Sorry, I couldn’t find relevant legal information for that query."

        except Exception as e:
            answer = f"⚠️ Error while processing your question: {str(e)}"

        # ✅ Log bot's response
        ChatMessage.objects.create(session=session, sender='bot', message_text=answer)

        return JsonResponse({
            'username': username,
            'question': question,
            'answer': answer
        })

    # ✅ Handle invalid requests
    return JsonResponse({'error': 'Invalid request method'}, status=405)


def query_view(request):
    query = request.GET.get("q", "").strip().lower()

    # 💬 Small talk / casual replies
    small_talk = {
        "hi": "Hi there! How are you today?",
        "hye": "Hey! How are you doing?",
        "hello": "Hello! How can I assist you with legal information today?",
        "hey": "Hey! How are you doing?",
        "thanks": "You're welcome 😊",
        "thank you": "You're welcome 😊",
        "bye": "Goodbye! Take care 👋",
        "how are you": "I'm just a bot, but I’m doing great! How about you?"
    }

    # Check for small talk first
    if query in small_talk:
        return JsonResponse({"results": [small_talk[query]]})

    # 🧠 Otherwise process legal/AI query
    try:
        result = query_vector_store(query)
        return JsonResponse({"results": [result]})
    except Exception as e:
        return JsonResponse({"results": [f"❌ Error fetching AI response: {e}"]})
