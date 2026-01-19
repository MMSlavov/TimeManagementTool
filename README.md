# Time Management Tool

An AI-powered personal time management application that helps you define goals and automatically generates tailored weekly and daily task plans.

## Features

- 🎯 **Goal Management**: Create and organize personal/professional goals
- 🤖 **AI Task Generation**: Automatically break down goals into actionable tasks ✅
- 📅 **Smart Scheduling**: AI-powered task prioritization and timeline suggestions ✅
- 📊 **Progress Tracking**: Track completion and get insights (coming soon)
- 🔄 **Adaptive Planning**: AI learns from your feedback to improve suggestions (coming soon)

## Tech Stack

**Backend:**
- Python 3.10+
- FastAPI
- SQLAlchemy + SQLite
- OpenAI/Anthropic API (for AI features)

**Frontend:**
- React 18
- Vite
- Axios

## Quick Start

### Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and add your OpenAI or Anthropic API key:
# OPENAI_API_KEY=sk-your-key-here
# AI_PROVIDER=openai

# Run server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

### Access the Application

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Project Structure

```
TimeManagementTool/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── api/      # API endpoints
│   │   ├── models/   # Database models
│   │   ├── schemas/  # Pydantic schemas
│   │   ├── services/ # Business logic
│   │   └── main.py   # FastAPI app
│   └── requirements.txt
├── frontend/          # React frontend
│   ├── src/
│   │   ├── api/      # API client
│   │   ├── components/
│   │   ├── pages/
│   │   └── App.jsx
│   └── package.json
└── README.md
```

## Development

### Backend Development
```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

### Frontend Development
```bash
cd frontend
npm run dev
```

## License

MIT
