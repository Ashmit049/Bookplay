# BookPlay — AI Audiobook Generator

BookPlay is a modern, full-stack application that transforms written books and stories into immersive, multi-speaker audiobooks using AI. The platform detects characters, assigns unique voices, analyzes the emotional context of scenes, and automatically generates high-quality audio using the ElevenLabs Text-to-Speech API.

## 🌟 Features

- **Automated Processing Pipeline**: Analyzes uploaded text, identifies speakers, and determines the emotional tone (joy, anger, sadness, fear, etc.) for each scene.
- **Dynamic Voice Casting**: Automatically maps detected characters to unique ElevenLabs voices.
- **Cinematic Audio Generation**: Uses advanced prompt-steering and emotional context to generate expressive, lifelike narrations and dialogue.
- **Interactive Audio Player**: A custom-built player featuring interactive scene scrubbing, live emotion display, and playback speed control (0.5x to 2x).
- **Personalized Library Dashboard**: Manages generated audiobooks with dynamic, generative gradient book covers based on title hashes.
- **User Accounts & Statistics**: Secure user authentication (registration, login, profile management) and a detailed personal statistics dashboard tracking generation history and emotion distribution.
- **Premium UI**: A responsive, dark-mode-first glassmorphism design with polished animations.

## 🛠️ Tech Stack

### Frontend
- **Framework**: React (Bootstrapped with Vite)
- **Routing**: React Router DOM
- **Styling**: Vanilla CSS (CSS Variables, Flexbox, CSS Grid) with a custom design system.

### Backend
- **Framework**: Python with Flask
- **Database**: SQLite (managed via SQLAlchemy ORM)
- **Authentication**: JWT token-based auth with bcrypt password hashing
- **Integration**: ElevenLabs API for voice generation
- **Audio Processing**: Mutagen for precise MP3 duration extraction

## 📝 Prerequisites

- **Node.js** (v16 or higher recommended)
- **Python** (3.8 or higher)
- **ElevenLabs API Key**: Required for audio generation.

## 🚀 Getting Started

### 1. Backend Setup

Open a terminal and navigate to the `backend` directory:
```bash
cd backend
```

Create and activate a virtual environment:
```bash
# On Windows
python -m venv .venv
.venv\Scripts\activate

# On Mac/Linux
python3 -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:
```bash
pip install -r requirements.txt
# If mutagen is not in requirements.txt, ensure it's installed:
pip install mutagen
```

Configure your environment variables:
Create a `.env` file in the `backend` directory and add your secret keys:
```env
# backend/.env
SECRET_KEY=your_secure_random_key_here
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
```

Run the backend development server:
```bash
python app.py
```
*The backend runs on `http://localhost:5000`.*

### 2. Frontend Setup

Open a new terminal session and navigate to the `frontend` directory:
```bash
cd frontend
```

Install Node dependencies:
```bash
npm install
```

Start the Vite development server:
```bash
npm run dev
```
*The frontend runs on `http://localhost:5173` (default).*

## 📂 Project Structure

```text
BookPlay/
├── backend/
│   ├── app.py                # Main Flask entry point
│   ├── auth.py               # Authentication and profile routes
│   ├── api.py                # Core API endpoints & processing logic
│   ├── models.py             # SQLAlchemy database models
│   ├── services/
│   │   ├── analyzer.py       # (If present) Text analysis service
│   │   └── audio_generator.py# ElevenLabs TTS integration & emotion routing
│   ├── requirements.txt      # Python dependencies
│   ├── instance/             # Contains the local SQLite database
│   └── audio/                # Stores generated mp3 files locally
│
└── frontend/
    ├── public/
    │   └── logo.png          # App branding
    ├── src/
    │   ├── api.js            # Axios client wrappers for making backend calls
    │   ├── App.jsx           # React Router setup
    │   ├── main.jsx          # React DOM mounting
    │   ├── index.css         # Global styles and design system tokens
    │   ├── components/       # Reusable UI components (Sidebar, Topbar)
    │   ├── context/          # React context providers (AuthContext)
    │   └── pages/            # Main application views:
    │       ├── Landing.jsx
    │       ├── Dashboard.jsx
    │       ├── Upload.jsx
    │       ├── BookPlayer.jsx
    │       ├── Stats.jsx
    │       ├── Profile.jsx
    │       ├── Login.jsx
    │       └── Signup.jsx
    ├── package.json          # Node dependencies and scripts
    └── vite.config.js        # Vite configuration
```
