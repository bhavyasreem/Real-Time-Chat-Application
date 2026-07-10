from pymongo import MongoClient
import datetime

# Connection string
MONGO_URI = "mongodb+srv://ganeshmekala608_db_user:Ganesh%40143@cluster0.vfipasx.mongodb.net/"
client = MongoClient(MONGO_URI)
db = client['chat_db']

users_col = db['users']
chats_col = db['chats']
counters_col = db['counters']

def seed():
    print("--- SEEDING MONGODB DATABASE ---")
    
    # 1. Clear existing data
    users_col.delete_many({})
    chats_col.delete_many({})
    counters_col.delete_many({})
    print("Cleared existing users, chats, and counters collections.")
    
    # 2. Insert counters
    counters_col.insert_many([
        {"_id": "user_id", "val": 105}, # next user will be 106
        {"_id": "chat_id", "val": 9}    # next chat will be 10
    ])
    
    # 3. Seed Users
    users = [
        {
            "user_id": 101,
            "full_name": "Rahul Sharma",
            "username": "rahul",
            "email": "rahul@gmail.com",
            "password": "rahul123",
            "profile_image": "https://api.dicebear.com/7.x/bottts/svg?seed=rahul",
            "is_online": False,
            "is_typing_to": None
        },
        {
            "user_id": 102,
            "full_name": "Sneha Reddy",
            "username": "sneha",
            "email": "sneha@gmail.com",
            "password": "sneha123",
            "profile_image": "https://api.dicebear.com/7.x/bottts/svg?seed=sneha",
            "is_online": False,
            "is_typing_to": None
        },
        {
            "user_id": 103,
            "full_name": "Amit Verma",
            "username": "amit",
            "email": "amit@gmail.com",
            "password": "amit123",
            "profile_image": "https://api.dicebear.com/7.x/bottts/svg?seed=amit",
            "is_online": False,
            "is_typing_to": None
        },
        {
            "user_id": 104,
            "full_name": "Priya Patel",
            "username": "priya",
            "email": "priya@gmail.com",
            "password": "priya123",
            "profile_image": "https://api.dicebear.com/7.x/bottts/svg?seed=priya",
            "is_online": False,
            "is_typing_to": None
        },
        {
            "user_id": 105,
            "full_name": "Vikram Singh",
            "username": "vikram",
            "email": "vikram@gmail.com",
            "password": "vikram123",
            "profile_image": "https://api.dicebear.com/7.x/bottts/svg?seed=vikram",
            "is_online": False,
            "is_typing_to": None
        }
    ]
    users_col.insert_many(users)
    print(f"Seeded {len(users)} users.")
    
    # 4. Seed Chats
    now = datetime.datetime.now(datetime.UTC)
    chats = [
        {
            "chat_id": 1,
            "sender": "rahul",
            "receiver": "sneha",
            "message": "Hi Sneha! Have you checked out the new Real-Time Chat App built with Django and MongoDB Atlas? 🚀",
            "sent_at": now - datetime.timedelta(hours=2)
        },
        {
            "chat_id": 2,
            "sender": "rahul",
            "receiver": "sneha",
            "message": "It has complete editing, deleting, typing states, and a dark/light mode toggle!",
            "sent_at": now - datetime.timedelta(hours=1, minutes=58)
        },
        {
            "chat_id": 3,
            "sender": "sneha",
            "receiver": "rahul",
            "message": "Hey Rahul! Oh wow, yes, I am currently logged in! This interface is super smooth and responsive. 😍",
            "sent_at": now - datetime.timedelta(hours=1, minutes=55)
        },
        {
            "chat_id": 4,
            "sender": "sneha",
            "receiver": "rahul",
            "message": "I love the clean dark mode styling!",
            "sent_at": now - datetime.timedelta(hours=1, minutes=54)
        },
        {
            "chat_id": 5,
            "sender": "rahul",
            "receiver": "sneha",
            "message": "Awesome! Try sending some emojis or typing, I will see the typing status indicator in real-time.",
            "sent_at": now - datetime.timedelta(hours=1, minutes=50)
        },
        {
            "chat_id": 6,
            "sender": "amit",
            "receiver": "rahul",
            "message": "Hey Rahul, let's meet up at the library at 3 PM to review the Django REST Framework API structure.",
            "sent_at": now - datetime.timedelta(hours=1, minutes=30)
        },
        {
            "chat_id": 7,
            "sender": "rahul",
            "receiver": "amit",
            "message": "Sounds good Amit! I'll bring my laptop. Let's finish the CRUD endpoints.",
            "sent_at": now - datetime.timedelta(hours=1, minutes=28)
        },
        {
            "chat_id": 8,
            "sender": "priya",
            "receiver": "sneha",
            "message": "Sneha, are you free for a coffee break in 10 minutes? Let's check out the new café down the street.",
            "sent_at": now - datetime.timedelta(minutes=45)
        },
        {
            "chat_id": 9,
            "sender": "sneha",
            "receiver": "priya",
            "message": "Absolutely, Priya! I'll meet you at the main gate. I need a break from coding.",
            "sent_at": now - datetime.timedelta(minutes=43)
        }
    ]
    chats_col.insert_many(chats)
    print(f"Seeded {len(chats)} chats.")
    print("--- SEEDING COMPLETED SUCCESSFULLY ---")

if __name__ == "__main__":
    seed()
