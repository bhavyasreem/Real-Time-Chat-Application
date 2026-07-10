import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .db import (
    db_register_user,
    db_get_users,
    db_get_user_by_id,
    db_update_user,
    db_delete_user,
    db_login_user,
    db_logout_user,
    db_send_message,
    db_get_messages,
    db_update_message,
    db_delete_message,
    db_get_conversations,
    db_get_conversation_history,
    db_update_typing_status
)

# --- MODULE 1: USER MANAGEMENT ---

@csrf_exempt
def register_user(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Only POST requests are allowed"}, status=405)
    
    try:
        data = json.loads(request.body)
        full_name = data.get('full_name')
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        profile_image = data.get('profile_image', 'profile.png')
        
        if not all([full_name, username, email, password]):
            return JsonResponse({"error": "Missing required fields"}, status=400)
            
        user = db_register_user(
            full_name=full_name,
            username=username,
            email=email,
            password=password,
            profile_image=profile_image
        )
        return JsonResponse(user, status=201)
        
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def get_users(request):
    if request.method != 'GET':
        return JsonResponse({"error": "Only GET requests are allowed"}, status=405)
        
    search_query = request.GET.get('search', '')
    users = db_get_users(search_query)
    return JsonResponse(users, safe=False)

@csrf_exempt
def update_user(request, user_id):
    if request.method != 'PUT':
        return JsonResponse({"error": "Only PUT requests are allowed"}, status=405)
        
    try:
        data = json.loads(request.body)
        # Filter only fields we allow updating
        allowed_fields = ['full_name', 'email', 'profile_image', 'password', 'is_online', 'is_typing_to']
        update_data = {k: v for k, v in data.items() if k in allowed_fields}
        
        user = db_update_user(user_id, update_data)
        if not user:
            return JsonResponse({"error": "User not found"}, status=404)
            
        return JsonResponse(user)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def delete_user(request, user_id):
    if request.method != 'DELETE':
        return JsonResponse({"error": "Only DELETE requests are allowed"}, status=405)
        
    if db_delete_user(user_id):
        return JsonResponse({"message": "User deleted successfully"})
    else:
        return JsonResponse({"error": "User not found"}, status=404)

@csrf_exempt
def login_user(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Only POST requests are allowed"}, status=405)
        
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return JsonResponse({"error": "Username and password are required"}, status=400)
            
        user = db_login_user(username, password)
        if user:
            return JsonResponse(user)
        else:
            return JsonResponse({"error": "Invalid username or password"}, status=401)
            
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

@csrf_exempt
def logout_user(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Only POST requests are allowed"}, status=405)
        
    try:
        data = json.loads(request.body)
        username = data.get('username')
        
        if not username:
            return JsonResponse({"error": "Username is required"}, status=400)
            
        user = db_logout_user(username)
        if user:
            return JsonResponse({"message": "Logout successful"})
        else:
            return JsonResponse({"error": "User not found"}, status=404)
            
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

# --- MODULE 2: CHAT MANAGEMENT ---

@csrf_exempt
def send_message(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Only POST requests are allowed"}, status=405)
        
    try:
        data = json.loads(request.body)
        sender = data.get('sender')
        receiver = data.get('receiver')
        message = data.get('message')
        
        if not all([sender, receiver, message]):
            return JsonResponse({"error": "Missing required fields"}, status=400)
            
        chat = db_send_message(sender, receiver, message)
        return JsonResponse(chat, status=201)
        
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def get_messages(request):
    if request.method != 'GET':
        return JsonResponse({"error": "Only GET requests are allowed"}, status=405)
        
    chats = db_get_messages()
    return JsonResponse(chats, safe=False)

@csrf_exempt
def update_message(request, chat_id):
    if request.method != 'PUT':
        return JsonResponse({"error": "Only PUT requests are allowed"}, status=405)
        
    try:
        data = json.loads(request.body)
        message = data.get('message')
        
        if not message:
            return JsonResponse({"error": "Message content is required"}, status=400)
            
        chat = db_update_message(chat_id, message)
        if not chat:
            return JsonResponse({"error": "Message not found"}, status=404)
            
        return JsonResponse(chat)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def delete_message(request, chat_id):
    if request.method != 'DELETE':
        return JsonResponse({"error": "Only DELETE requests are allowed"}, status=405)
        
    if db_delete_message(chat_id):
        return JsonResponse({"message": "Message deleted successfully"})
    else:
        return JsonResponse({"error": "Message not found"}, status=404)

# --- MODULE 3: CONVERSATION MANAGEMENT ---

@csrf_exempt
def get_conversations(request):
    if request.method != 'GET':
        return JsonResponse({"error": "Only GET requests are allowed"}, status=405)
        
    username = request.GET.get('username')
    conversations = db_get_conversations(username)
    return JsonResponse(conversations, safe=False)

@csrf_exempt
def get_conversation_history(request, username):
    if request.method != 'GET':
        return JsonResponse({"error": "Only GET requests are allowed"}, status=405)
        
    current_user = request.GET.get('current_user')
    if not current_user:
        return JsonResponse({"error": "current_user query parameter is required"}, status=400)
        
    chats = db_get_conversation_history(current_user, username)
    return JsonResponse(chats, safe=False)

# --- BONUS FEATURE: TYPING STATUS ---

@csrf_exempt
def update_typing_status(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Only POST requests are allowed"}, status=405)
        
    try:
        data = json.loads(request.body)
        username = data.get('username')
        typing_to = data.get('typing_to')
        
        if not username:
            return JsonResponse({"error": "username is required"}, status=400)
            
        user = db_update_typing_status(username, typing_to)
        if not user:
            return JsonResponse({"error": "User not found"}, status=404)
            
        return JsonResponse({"message": "Typing status updated successfully"})
        
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
