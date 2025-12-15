
from django.shortcuts import render,redirect
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.models import User
from .models import ChatSession, ChatMessage
from utils.vector_store import query_vector_store
import datetime


def ai_frontend(request):
    return render(request, 'aifrontend.html')



def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            messages.success(request, "Registration successful! Please login.")
            return redirect("login")

    return render(request, "register.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome, {user.username}!")
            return redirect('/')
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, "login.html")


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')

@csrf_exempt
def ask_ai(request):
    if request.method == 'POST':
        question = request.POST.get('question', '').strip()
        username = request.POST.get('username', 'guest').strip()

        if not question:
            return JsonResponse({'error': 'No question provided'}, status=400)

        user, _ = User.objects.get_or_create(
            username=username,
            defaults={'email': f'{username}@example.com', 'password': 'defaultpassword'}
        )

        session, _ = ChatSession.objects.get_or_create(user=user, ended_at=None)

        ChatMessage.objects.create(session=session, sender='user', message_text=question)

        try:
            answer = query_vector_store(question)

            if not answer or answer.strip() == "":
                answer = "Sorry, I couldn’t find relevant legal information for that query."

        except Exception as e:
            answer = f"⚠️ Error while processing your question: {str(e)}"

        ChatMessage.objects.create(session=session, sender='bot', message_text=answer)

        return JsonResponse({
            'username': username,
            'question': question,
            'answer': answer
        })

    return JsonResponse({'error': 'Invalid request method'}, status=405)


def query_view(request):
    query = request.GET.get("q", "").strip().lower()

    small_talk = {
        "hi": "Hi there! How are you today?",
        "hye": "Hey! How are you doing?",
        "hyee": "Hey! How are you doing?",
        "hello": "Hello! How can I assist you with legal information today?",
        "hey": "Hey! How are you doing?",
        "thanks": "You're welcome 😊",
        "thank you": "You're welcome 😊",
        "bye": "Goodbye! Take care 👋",
        "how are you": "I'm just a bot, but I’m doing great! How about you?"
    }

    if query in small_talk:
        return JsonResponse({"results": [small_talk[query]]})

    try:
        result = query_vector_store(query)
        return JsonResponse({"results": [result]})
    except Exception as e:
        return JsonResponse({"results": [f"❌ Error fetching AI response: {e}"]})
