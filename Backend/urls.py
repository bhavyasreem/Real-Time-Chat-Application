"""
URL configuration for Backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # User Management APIs
    path('users/register/', views.register_user, name='register_user'),
    path('users/', views.get_users, name='get_users'),
    path('users/update/<int:user_id>/', views.update_user, name='update_user'),
    path('users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    
    # Basic Authentication APIs
    path('users/login/', views.login_user, name='login_user'),
    path('users/logout/', views.logout_user, name='logout_user'),
    
    # Chat Management APIs
    path('chats/send/', views.send_message, name='send_message'),
    path('chats/', views.get_messages, name='get_messages'),
    path('chats/update/<int:chat_id>/', views.update_message, name='update_message'),
    path('chats/delete/<int:chat_id>/', views.delete_message, name='delete_message'),
    
    # Typing Status API (Bonus Feature)
    path('chats/typing/', views.update_typing_status, name='update_typing_status'),
    
    # Conversation Management APIs
    path('conversation/', views.get_conversations, name='get_conversations'),
    path('conversation/<str:username>/', views.get_conversation_history, name='get_conversation_history'),
]

