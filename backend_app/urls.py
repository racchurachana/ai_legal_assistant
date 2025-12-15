
from django.urls import path
from . import views

from django.urls import path
from . import views



urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    path('', views.ai_frontend, name='ai_frontend'),
    path('ask-ai/', views.ask_ai, name='ask_ai'),
    path("api/query/", views.query_view, name="query_view"),

]