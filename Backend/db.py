from pymongo import MongoClient
import datetime
import re

# Connect to MongoDB Atlas using the provided connection string
MONGO_URI = "mongodb+srv://ganeshmekala608_db_user:Ganesh%40143@cluster0.vfipasx.mongodb.net/"
client = MongoClient(MONGO_URI)
db = client['chat_db']  # Custom database name

users_col = db['users']
chats_col = db['chats']
counters_col = db['counters']

# --- AUTO-INCREMENT HELPER ---
def get_next_id(sequence_name, start_val=1):
    seq = counters_col.find_one_and_update(
        {'_id': sequence_name},
        {'$inc': {'val': 1}},
        upsert=True,
        return_document=True
    )
    if seq['val'] < start_val:
        counters_col.update_one({'_id': sequence_name}, {'$set': {'val': start_val}})
        return start_val
    return seq['val']

# --- SERIALIZATION HELPERS ---
def serialize_mongo_user(doc):
    if not doc:
        return None
    return {
        "user_id": doc["user_id"],
        "full_name": doc["full_name"],
        "username": doc["username"],
        "email": doc["email"],
        "password": doc["password"],
        "profile_image": doc.get("profile_image", "profile.png"),
        "is_online": doc.get("is_online", False),
        "is_typing_to": doc.get("is_typing_to", None)
    }

def serialize_mongo_chat(doc):
    if not doc:
        return None
    sent_at_val = doc.get("sent_at")
    if isinstance(sent_at_val, datetime.datetime):
        sent_at_str = sent_at_val.strftime('%Y-%m-%d %H:%M:%S')
    else:
        sent_at_str = str(sent_at_val) if sent_at_val else ""
    return {
        "chat_id": doc["chat_id"],
        "sender": doc["sender"],
        "receiver": doc["receiver"],
        "message": doc["message"],
        "sent_at": sent_at_str
    }

# --- USER OPERATIONS ---
def db_register_user(full_name, username, email, password, profile_image="profile.png"):
    if users_col.find_one({"username": username}):
        raise ValueError("Username already exists")
    if users_col.find_one({"email": email}):
        raise ValueError("Email already exists")
        
    user_id = get_next_id("user_id", start_val=101)
    
    doc = {
        "user_id": user_id,
        "full_name": full_name,
        "username": username,
        "email": email,
        "password": password,
        "profile_image": profile_image,
        "is_online": False,
        "is_typing_to": None
    }
    users_col.insert_one(doc)
    return serialize_mongo_user(doc)

def db_get_users(search_query=""):
    if search_query:
        regex = re.compile(search_query, re.IGNORECASE)
        query = {
            "$or": [
                {"full_name": {"$regex": regex}},
                {"username": {"$regex": regex}}
            ]
        }
    else:
        query = {}
        
    docs = users_col.find(query)
    return [serialize_mongo_user(doc) for doc in docs]

def db_get_user_by_id(user_id):
    doc = users_col.find_one({"user_id": int(user_id)})
    return serialize_mongo_user(doc)

def db_get_user_by_username(username):
    doc = users_col.find_one({"username": username})
    return serialize_mongo_user(doc)

def db_update_user(user_id, update_data):
    doc = users_col.find_one_and_update(
        {"user_id": int(user_id)},
        {"$set": update_data},
        return_document=True
    )
    return serialize_mongo_user(doc)

def db_delete_user(user_id):
    res = users_col.delete_one({"user_id": int(user_id)})
    return res.deleted_count > 0

def db_login_user(username, password):
    doc = users_col.find_one({"username": username, "password": password})
    if doc:
        # Mark online
        doc = users_col.find_one_and_update(
            {"user_id": doc["user_id"]},
            {"$set": {"is_online": True}},
            return_document=True
        )
        return serialize_mongo_user(doc)
    return None

def db_logout_user(username):
    doc = users_col.find_one_and_update(
        {"username": username},
        {"$set": {"is_online": False, "is_typing_to": None}},
        return_document=True
    )
    return serialize_mongo_user(doc)

# --- CHAT OPERATIONS ---
def db_send_message(sender, receiver, message):
    if not users_col.find_one({"username": sender}):
        raise ValueError(f"Sender '{sender}' does not exist")
    if not users_col.find_one({"username": receiver}):
        raise ValueError(f"Receiver '{receiver}' does not exist")
        
    chat_id = get_next_id("chat_id", start_val=1)
    
    doc = {
        "chat_id": chat_id,
        "sender": sender,
        "receiver": receiver,
        "message": message,
        "sent_at": datetime.datetime.now(datetime.UTC)
    }
    chats_col.insert_one(doc)
    return serialize_mongo_chat(doc)

def db_get_messages():
    docs = chats_col.find().sort("sent_at", 1)
    return [serialize_mongo_chat(doc) for doc in docs]

def db_update_message(chat_id, new_message):
    doc = chats_col.find_one_and_update(
        {"chat_id": int(chat_id)},
        {"$set": {"message": new_message}},
        return_document=True
    )
    return serialize_mongo_chat(doc)

def db_delete_message(chat_id):
    res = chats_col.delete_one({"chat_id": int(chat_id)})
    return res.deleted_count > 0

# --- CONVERSATION OPERATIONS ---
def db_get_conversations(username=None):
    if username:
        # Fetch unique partners for this user
        sent_to = chats_col.distinct("receiver", {"sender": username})
        received_from = chats_col.distinct("sender", {"receiver": username})
        partners = set(sent_to + received_from)
        
        conversations = []
        for partner in partners:
            partner_user = db_get_user_by_username(partner)
            if not partner_user:
                continue
                
            # Fetch latest message
            latest_doc = chats_col.find_one(
                {
                    "$or": [
                        {"sender": username, "receiver": partner},
                        {"sender": partner, "receiver": username}
                    ]
                },
                sort=[("sent_at", -1)]
            )
            
            conversations.append({
                "partner": partner_user,
                "last_message": serialize_mongo_chat(latest_doc) if latest_doc else None
            })
        return conversations
    else:
        # Fetch all unique pairs
        docs = chats_col.find().sort("sent_at", 1)
        pairs = set()
        for doc in docs:
            pair = tuple(sorted([doc["sender"], doc["receiver"]]))
            pairs.add(pair)
            
        conversations = []
        for p1, p2 in pairs:
            latest_doc = chats_col.find_one(
                {
                    "$or": [
                        {"sender": p1, "receiver": p2},
                        {"sender": p2, "receiver": p1}
                    ]
                },
                sort=[("sent_at", -1)]
            )
            conversations.append({
                "user1": p1,
                "user2": p2,
                "last_message": serialize_mongo_chat(latest_doc) if latest_doc else None
            })
        return conversations

def db_get_conversation_history(current_user, other_user):
    docs = chats_col.find({
        "$or": [
            {"sender": current_user, "receiver": other_user},
            {"sender": other_user, "receiver": current_user}
        ]
    }).sort("sent_at", 1)
    return [serialize_mongo_chat(doc) for doc in docs]

def db_update_typing_status(username, typing_to):
    doc = users_col.find_one_and_update(
        {"username": username},
        {"$set": {"is_typing_to": typing_to}},
        return_document=True
    )
    return serialize_mongo_user(doc)
