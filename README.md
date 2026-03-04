# Drishyamitra — AI-Powered Photo Management System

> An intelligent photo management platform with facial recognition, NLP chatbot, and automated delivery.

![Python](https://img.shields.io/badge/Python-3.8+-blue) ![React](https://img.shields.io/badge/React-18-cyan) ![Flask](https://img.shields.io/badge/Flask-3.0-green) ![DeepFace](https://img.shields.io/badge/DeepFace-Facenet512-orange)

## ✨ Features

- **🧠 AI Face Recognition** — DeepFace (Facenet512 + RetinaFace) auto-detects and recognizes faces
- **🤖 NLP Chatbot** — Groq-powered conversational AI for photo search and management
- **📧 Email Delivery** — Send photos via Gmail with one chat command
- **📱 WhatsApp Integration** — Stub for WhatsApp delivery (requires Twilio/Meta API)
- **📁 Smart Folders** — Auto-organize photos by person, event, and tags
- **🔒 Secure Auth** — JWT token-based authentication with bcrypt hashing
- **🎨 Premium UI** — Dark-themed React interface with glassmorphism and animations

## 🏗️ Architecture

```
Frontend (React + Vite)  →  REST API  →  Backend (Flask)
     Port 3000                              Port 5000
                                              ├── SQLAlchemy (SQLite/PostgreSQL)
                                              ├── DeepFace (Face Detection)
                                              ├── Groq API (NLP Chatbot)
                                              └── Gmail SMTP (Email Delivery)
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- pip & npm

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env       # Windows
# cp .env.example .env       # macOS/Linux
# Edit .env with your API keys
```

### 2. Frontend Setup

```bash
cd frontend
npm install
```

### 3. Configure API Keys

Edit `backend/.env`:

```env
GROQ_API_KEY=your-groq-api-key
GMAIL_ADDRESS=your-email@gmail.com
GMAIL_APP_PASSWORD=your-16-char-app-password
```

### 4. Run

**Backend** (Terminal 1):
```bash
cd backend
python start_server.py
```

**Frontend** (Terminal 2):
```bash
cd frontend
npm run dev
```

Open **http://localhost:3000** in your browser.

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login & get JWT token |
| GET | `/api/auth/me` | Get current user |
| POST | `/api/photos/upload` | Upload photos (multipart) |
| GET | `/api/photos` | List photos with filters |
| DELETE | `/api/photos/<id>` | Delete a photo |
| GET | `/api/people` | List recognized people |
| POST | `/api/people/label` | Label an unknown face |
| GET | `/api/people/unlabeled` | Get unlabeled faces |
| POST | `/api/chat` | Send message to AI chatbot |
| GET | `/api/delivery/history` | View delivery history |

## 🧪 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, React Router, Axios |
| Backend | Flask, Flask-SQLAlchemy, Flask-JWT-Extended |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Face AI | DeepFace, Facenet512, RetinaFace |
| Chatbot | Groq API (Llama 3.3 70B) |
| Email | Gmail SMTP with App Passwords |
| Auth | JWT + bcrypt |

## 🐳 Docker Deployment

```bash
docker-compose up --build
```

## 📁 Project Structure

```
├── backend/
│   ├── app/
│   │   ├── __init__.py         # App factory
│   │   ├── config.py           # Configuration
│   │   ├── extensions.py       # Flask extensions
│   │   ├── models/             # SQLAlchemy models
│   │   ├── services/           # Business logic
│   │   └── routes/             # API blueprints
│   ├── data/                   # Photo & face storage
│   ├── requirements.txt
│   └── start_server.py
├── frontend/
│   ├── src/
│   │   ├── components/         # UI components
│   │   ├── pages/              # Page views
│   │   ├── services/           # API client
│   │   └── context/            # Auth context
│   ├── package.json
│   └── vite.config.js
└── docker-compose.yml
```

## 📄 License

MIT License — Built for SmartBridge Project, VIT SEM 4.
