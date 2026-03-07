# Drishyamitra — AI-Powered Photo Management System

> An intelligent photo management platform with facial recognition, face clustering, NLP chatbot, and automated delivery.

![Python](https://img.shields.io/badge/Python-3.8+-blue) ![React](https://img.shields.io/badge/React-18-cyan) ![Flask](https://img.shields.io/badge/Flask-3.0-green) ![DeepFace](https://img.shields.io/badge/DeepFace-Facenet512-orange)

## ✨ Features

- **🧠 AI Face Recognition** — DeepFace (Facenet512 + RetinaFace) auto-detects and recognizes faces on upload
- **👥 Face Clustering** — Unlabeled faces are automatically grouped by similarity using embedding-based clustering; name each cluster once and the label propagates to all matching faces
- **🖼️ Photo Lightbox** — Click any photo in the dashboard or chat to view it full-screen with keyboard navigation (← → Esc)
- **🤖 NLP Chatbot** — Groq-powered conversational AI for photo search, delivery, and management
- **📧 Email Delivery** — Send photos via Gmail with one chat command
- **📱 WhatsApp Integration** — Stub for WhatsApp delivery (requires Twilio/Meta API)
- **📁 Smart Folders** — Organize photos by person, event, and tags
- **🔒 Secure Auth** — JWT token-based authentication with bcrypt hashing
- **🎨 Premium UI** — Dark-themed React interface with glassmorphism and animations

## 🏗️ Architecture

```
Frontend (React + Vite)  →  REST API  →  Backend (Flask)
     Port 3000                              Port 5000
                                              ├── SQLAlchemy (SQLite/PostgreSQL)
                                              ├── DeepFace (Face Detection + Clustering)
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

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login & get JWT token |
| GET | `/api/auth/me` | Get current user |

### Photos
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/photos/upload` | Upload photos (multipart) |
| GET | `/api/photos` | List photos with filters |
| GET | `/api/photos/<id>` | Get single photo with faces |
| DELETE | `/api/photos/<id>` | Delete a photo |
| GET | `/api/photos/file/<filename>` | Serve photo file |
| GET | `/api/photos/face/<filename>` | Serve face crop image |
| GET | `/api/photos/search?q=` | Search photos |
| GET | `/api/photos/folders` | List folders |

### People & Face Labeling
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/people` | List recognized people |
| POST | `/api/people` | Create a person |
| PUT | `/api/people/<id>` | Update person name |
| DELETE | `/api/people/<id>` | Delete a person |
| GET | `/api/people/<id>/photos` | Get photos of a person |
| POST | `/api/people/label` | Label a single face |
| GET | `/api/people/unlabeled` | Get all unlabeled faces |
| GET | `/api/people/clusters` | Cluster unlabeled faces by similarity |
| POST | `/api/people/label-cluster` | Label entire face clusters at once |

### Chat & Delivery
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Send message to AI chatbot |
| GET | `/api/delivery/history` | View delivery history |

## 🧪 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, React Router, Axios |
| Backend | Flask, Flask-SQLAlchemy, Flask-JWT-Extended |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Face AI | DeepFace, Facenet512, RetinaFace |
| Clustering | Cosine similarity + Union-Find (pure NumPy) |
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
│   │   ├── models/             # SQLAlchemy models (User, Photo, Face, Person, Delivery)
│   │   ├── services/           # Business logic (face_service, photo_service, chat, email)
│   │   └── routes/             # API blueprints (auth, photos, people, chat, delivery)
│   ├── data/                   # Photo & face crop storage
│   ├── requirements.txt
│   └── start_server.py
├── frontend/
│   ├── src/
│   │   ├── components/         # PhotoGallery, PhotoLightbox, BatchLabelModal, PersonSidebar, etc.
│   │   ├── pages/              # DashboardPage, ChatPage, LoginPage, RegisterPage
│   │   ├── services/           # API client (Axios)
│   │   └── context/            # Auth context (JWT)
│   ├── package.json
│   └── vite.config.js
└── docker-compose.yml
```

## 📄 License

MIT License — Built for SmartBridge Project, VIT SEM 4.
