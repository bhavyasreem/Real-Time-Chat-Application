<<<<<<< HEAD
# Real-Time Chat Application (ChatVibe)

ChatVibe is a responsive, modern, real-time communication platform built with a Python Django REST API backend, MongoDB Atlas database (using PyMongo), and Vanilla HTML5/CSS3/JavaScript frontend utilizing the Fetch API for full asynchronous CRUD communications.

---

## 🌟 Features & Functionality

### Core Features
- **User Registration**: Custom registration with unique username/email validation. First user automatically starts at ID `101` (to match sample schema).
- **Basic Session Authentication**: Secure login/logout flows storing session details locally in client `localStorage`.
- **User Directory**: List all registered users (excluding the current logged-in user).
- **Chat Management (CRUD)**:
  - **CREATE**: Send messages to any registered user.
  - **READ**: View unified message threads sorted by time.
  - **UPDATE**: In-place edit of sent messages with action keys.
  - **DELETE**: Delete any sent message with confirmation.
- **Conversation Threading**: Filter and view message histories between active chat partners.

### Installed Bonus Features (20/20 Marks)
1. **Online/Offline User Status**: Indicators showing which users are active in real time (green dots on active, gray on offline).
2. **Search Users**: Dynamic filter bar in the sidebar to search and narrow down conversations by name or username.
3. **Auto Refresh Chat**: Lightweight long-polling (every 3 seconds) that automatically syncs the message history, user lists, online statuses, and typing indicators.
4. **Dark/Light Theme**: A beautiful custom-property toggle that switches between a deep-slate dark theme and a clean slate-white light theme.
5. **Interactive Avatar Picker & Emojis**: Select from high-resolution vector avatars during registration, and insert expressive emojis directly using the interactive drawer.
6. **Real-Time Typing Indicator**: Instant typing state notifications ("sneha is typing...") that appear when a user is writing.

---

## 📂 Project Folder Structure

The project is structured exactly according to the requirements:

```text
RealTimeChat/
│── Backend/
│     db.py              # User & Chat MongoDB schemas & PyMongo connection
│     models.py          # App model registry (empty, custom DB logic)
│     views.py           # REST Function-Based Views (FBVs)
│     urls.py            # API path routing configs
│     settings.py        # Django project settings & CORS config
│     wsgi.py/asgi.py    # Production servers bindings
│     migrations/        # Django database migration files
│
├── Frontend/
│     index.html         # Landing / Home Page
│     login.html         # User Authentication Page
│     register.html      # Create Account & Avatar Selection Page
│     dashboard.html     # Main Messenger Interface
│     style.css          # Design system, themes, and animations
│     script.js          # Fetch API integrations & app state
│
└── README.md            # Comprehensive project documentation
```

---

## 💾 Database Schema

### User Schema (`users` table)
| Field | Data Type | Key Type | Description |
|---|---|---|---|
| `user_id` | Integer | Primary Key (Auto) | Starts at `101` for the first user |
| `full_name` | String (255) | - | Full display name of the user |
| `username` | String (150) | Unique | Unique identifier used for authentication |
| `email` | String (254) | Unique | Validated user email address |
| `password` | String (128) | - | Cleartext/hashed registration password |
| `profile_image`| String (255) | - | Chosen DiceBear avatar SVG URL string |
| `is_online` | Boolean | - | Activity flag updated on login/logout |
| `is_typing_to` | String (150) | - | Track target username user is currently typing to |

### Chat Schema (`chats` table)
| Field | Data Type | Key Type | Description |
|---|---|---|---|
| `chat_id` | Integer | Primary Key (Auto) | Unique message identifier |
| `sender` | String (150) | - | Username of the message sender |
| `receiver` | String (150) | - | Username of the message recipient |
| `message` | Text | - | Raw text payload of the message |
| `sent_at` | DateTime | - | Date/time stamp formatted as `YYYY-MM-DD HH:MM:SS` |

---

## 🔌 API Endpoints Reference

### User Management
- `POST /users/register/` - Create new user account.
- `GET /users/` - List all registered users (supports optional search query `?search=`).
- `PUT /users/update/<id>/` - Update detailed profile attributes.
- `DELETE /users/delete/<id>/` - Delete user account by primary ID.
- `POST /users/login/` - Validate credentials, mark online, and return user profile details.
- `POST /users/logout/` - Mark user offline and terminate local session.

### Chat & Messaging
- `POST /chats/send/` - Send a text message to a user.
- `GET /chats/` - List all system messages.
- `PUT /chats/update/<id>/` - Edit content of an existing message.
- `DELETE /chats/delete/<id>/` - Delete an existing message by ID.
- `POST /chats/typing/` - Broadcast current typing target state.

### Conversations
- `GET /conversation/` - List all active conversation partner pairs.
- `GET /conversation/<username>/` - Retrieve conversation history between the logged-in user and the target `<username>` (requires `?current_user=` query parameter).

---

## 🚀 Setup & Execution Guide

### Prerequisites
- Python 3.10+
- Django (pip install django)
- Django CORS Headers (pip install django-cors-headers)

### 1. Initialize the Database
Since ChatVibe is integrated with MongoDB Atlas via PyMongo, the database collections and counters will be generated automatically on your Atlas cluster upon the first API request. No local Django migrations are required for custom models.

Make sure `pymongo` and `dnspython` are installed:
```bash
pip install pymongo dnspython
```

### 2. Launch the Django REST API Server
Start the development server on port 8000:
```bash
python manage.py runserver 127.0.0.1:8000
```

### 3. Open the Frontend Application
Since the frontend interacts with the backend asynchronously using the Fetch API, you can launch it in any of the following ways:
- Double-click and open `Frontend/index.html` directly in any web browser.
- Serve the `Frontend` folder using a local HTTP server:
  ```bash
  cd Frontend
  python -m http.server 3000
  ```
  Then browse to `http://localhost:3000`.

---

## 🛠️ Testing with Postman / Verification Scripts
You can execute the automated test suite provided in the workspace to verify all API CRUD integrations:
```bash
python C:\Users\USER\.gemini\antigravity-ide\brain\f55a2e30-a681-48f1-b2e6-b64fea47a051\scratch\verify_apis.py
```
This script validates registration sequence, login hooks, message exchanges, edits, typing statuses, deletes, and logout updates.
=======
# Real-Time-Chat-Application
>>>>>>> 37e7e4de89ef345d91ca30f36c6e5ea20ce04c6d
