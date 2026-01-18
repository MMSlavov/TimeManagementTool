# 🚀 Quick Start Guide

## First Time Setup (5 minutes)

1. **Run the setup script:**
   ```powershell
   .\setup.ps1
   ```

2. **Configure your API keys:**
   - Open `backend\.env` in a text editor
   - Add your OpenAI or Anthropic API key:
     ```
     OPENAI_API_KEY=sk-your-key-here
     AI_PROVIDER=openai
     ```

## Running the Application

### Option 1: Manual Start (Recommended for Development)

**Terminal 1 - Backend:**
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm run dev
```

### Option 2: Automated Start
```powershell
.\start.ps1
```

## Access Points

- **Frontend App:** http://localhost:5173
- **API Documentation:** http://localhost:8000/docs
- **API Health Check:** http://localhost:8000/health

## What You Can Do Now

✅ **Current Features (Sprint 0-1):**
- Create goals with categories (fitness, career, learning, personal)
- Set priorities (1-5) and deadlines
- View all your goals in a card layout
- View goal details with tasks
- Delete goals

🚧 **Coming Soon (Sprint 2):**
- AI-powered task generation from goals
- Automatic task breakdown and scheduling
- Smart prioritization

## Project Structure

```
TimeManagementTool/
├── backend/          # FastAPI backend (Python)
│   ├── app/
│   │   ├── api/      # REST endpoints
│   │   ├── models/   # Database models
│   │   ├── schemas/  # Request/response schemas
│   │   └── main.py
│   └── timemanager.db  # SQLite database (auto-created)
│
└── frontend/         # React frontend
    ├── src/
    │   ├── api/      # API client
    │   ├── components/  # UI components
    │   └── pages/    # Page views
    └── package.json
```

## Troubleshooting

**Backend won't start:**
- Make sure Python 3.10+ is installed: `python --version`
- Check if port 8000 is already in use
- Ensure virtual environment is activated

**Frontend won't start:**
- Make sure Node.js is installed: `node --version`
- Try `npm install` in the frontend directory
- Check if port 5173 is already in use

**CORS errors:**
- Make sure backend is running first
- Check that CORS_ORIGINS in `.env` includes `http://localhost:5173`

**Database issues:**
- Delete `backend/timemanager.db` and restart backend (will recreate)

## Next Steps

1. **Try the app:** Create your first goal!
2. **Read the full README.md** for detailed documentation
3. **Check backend/README.md** for API endpoints
4. **Check frontend/README.md** for UI components

## Development Tips

- Backend auto-reloads on code changes (`--reload` flag)
- Frontend hot-reloads automatically
- Use the API docs at `/docs` to test endpoints
- SQLite database file is in `backend/timemanager.db`

## Need Help?

- API Documentation: http://localhost:8000/docs
- Check the README files in each directory
- Review the code comments for implementation details
