# Sprint 2: AI Integration - Testing Guide

## ✅ What's Been Implemented

### Backend (Python/FastAPI)
1. **AI Service Module** (`app/services/ai_service.py`)
   - Support for OpenAI GPT-4 and Anthropic Claude
   - Intelligent prompt engineering for task generation
   - Automatic task prioritization and timeline suggestions
   - Fallback task generation if AI fails
   - Error handling and retry logic

2. **AI API Endpoints** (`app/api/ai.py`)
   - `POST /api/goals/{id}/generate-tasks` - Generate AI tasks
   - `POST /api/goals/{id}/regenerate-tasks` - Regenerate tasks
   - Integrated with existing goal and task CRUD operations

### Frontend (React)
1. **AI Task Generation UI**
   - 🤖 "Generate Tasks" button on each goal card
   - Loading states while AI processes
   - Enhanced task display with AI indicators
   - Task metadata (duration, priority, due dates)
   - Improved modal with detailed task information

2. **Visual Enhancements**
   - Gradient AI button with hover effects
   - Task cards with rich metadata display
   - AI-generated tasks marked with 🤖 emoji
   - Responsive layout for task details

## 🧪 How to Test

### Prerequisites
You MUST have an API key configured:

1. **Edit `backend/.env`:**
   ```bash
   # For OpenAI
   OPENAI_API_KEY=sk-your-actual-key-here
   AI_PROVIDER=openai

   # OR for Anthropic
   ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
   AI_PROVIDER=anthropic
   ```

2. **Restart backend if needed** (it should auto-reload)

### Test Steps

#### 1. Create a Test Goal
1. Open http://localhost:5173
2. Fill out the goal form:
   - **Title**: "Learn Machine Learning"
   - **Description**: "Master ML fundamentals including supervised learning, neural networks, and practical implementations"
   - **Category**: learning
   - **Priority**: 4
   - **Deadline**: Set to 2 months from now
3. Click "Create Goal"

#### 2. Generate AI Tasks
**Method 1 - From Goal Card:**
1. Find your goal in the list
2. Click the 🤖 "Generate Tasks" button
3. Confirm the dialog
4. Wait for AI to generate tasks (5-10 seconds)
5. You should see a success message

**Method 2 - From Goal Details:**
1. Click "View Details" on a goal
2. If no tasks exist, you'll see a "Generate Tasks with AI" button
3. Click it and wait for generation

#### 3. Review Generated Tasks
1. Click "View Details" on the goal
2. You should see 5-8 AI-generated tasks with:
   - 🤖 emoji indicating AI generation
   - Clear, action-oriented titles
   - Detailed descriptions
   - Estimated duration in minutes
   - Priority levels (1-5)
   - Suggested due dates

**Example Expected Output:**
```
🤖 Research ML fundamentals and create learning plan
   Priority: 4 | ⏱️ 120 min | Due: Jan 8, 2026
   Description: Survey online courses, books, and resources...

🤖 Set up Python environment with ML libraries
   Priority: 4 | ⏱️ 90 min | Due: Jan 10, 2026
   Description: Install Python, Jupyter, NumPy, Pandas...

🤖 Complete introduction to supervised learning
   Priority: 3 | ⏱️ 180 min | Due: Jan 12, 2026
   Description: Study regression and classification algorithms...
```

#### 4. Test Different Goal Types

**Fitness Goal:**
- Title: "Run a 5K Marathon"
- Category: fitness
- Expected: Training schedule, nutrition tasks, gear preparation

**Career Goal:**
- Title: "Get Promoted to Senior Engineer"
- Category: career
- Expected: Skill development, project deliverables, networking tasks

**Personal Goal:**
- Title: "Organize Home Office"
- Category: personal
- Expected: Decluttering steps, furniture arrangement, supply organization

#### 5. Test Edge Cases

**No API Key:**
- Remove your API key from `.env`
- Restart backend
- Try generating tasks
- Should see error: "Failed to generate tasks"

**Invalid Goal:**
- Try accessing `/api/goals/9999/generate-tasks` directly
- Should get 404 error

**Regeneration:**
- Generate tasks for a goal
- Click "Generate Tasks" again
- Should create additional tasks (doesn't delete old ones)

## 🔍 Verify Backend

### Check API Documentation
Visit http://localhost:8000/docs and test the new endpoints:

1. Find `POST /api/goals/{goal_id}/generate-tasks`
2. Click "Try it out"
3. Enter a goal_id (e.g., 1)
4. Click "Execute"
5. Check the response

### Check Backend Logs
Watch the backend terminal for:
```
INFO: 127.0.0.1:xxxxx - "POST /api/goals/1/generate-tasks HTTP/1.1" 200 OK
```

### Check Database
```bash
cd backend
sqlite3 timemanager.db
SELECT * FROM tasks WHERE ai_generated = 1;
.exit
```

## 📊 Expected Results

### Success Indicators ✅
- [ ] "Generate Tasks" button appears on goal cards
- [ ] Button shows loading state while generating
- [ ] Success message appears after generation
- [ ] 5-8 tasks are created for the goal
- [ ] Tasks have 🤖 emoji in modal view
- [ ] Tasks show duration, priority, and due dates
- [ ] Tasks are logically ordered and relevant
- [ ] Backend logs show successful AI API calls

### What Good Tasks Look Like
- **Action-oriented**: Start with verbs (Research, Create, Complete, Practice)
- **Specific**: Clear what needs to be done
- **Measurable**: Includes duration estimates
- **Sequenced**: Logically ordered (setup → learn → practice → review)
- **Relevant**: Directly related to the goal
- **Time-bound**: Has suggested due dates

## 🐛 Troubleshooting

### "Failed to generate tasks" Error
- **Cause**: Missing or invalid API key
- **Fix**: Check `backend/.env` has valid `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`
- **Verify**: Test key at https://platform.openai.com/playground

### Backend Won't Start
- **Cause**: Configuration error
- **Fix**: Check `app/core/config.py` for syntax errors
- **Verify**: Run `python -c "from app.core.config import settings; print(settings.ai_provider)"`

### Frontend Shows "Cannot read property"
- **Cause**: API response format mismatch
- **Fix**: Check browser console for actual error
- **Verify**: Test endpoint directly at http://localhost:8000/docs

### No Tasks Generated
- **Cause**: AI API timeout or rate limit
- **Check**: Backend terminal for error messages
- **Fix**: Wait a moment and try again, or check AI provider status

### Tasks Don't Show in Modal
- **Cause**: Frontend not refreshing goal data
- **Fix**: Close and reopen the modal
- **Verify**: Check browser DevTools Network tab for successful API call

## 🎉 Success Criteria

Sprint 2 is complete when:
1. ✅ AI service successfully generates tasks from goals
2. ✅ Frontend shows "Generate Tasks" buttons
3. ✅ Generated tasks appear in goal details modal
4. ✅ Tasks have proper metadata (duration, priority, dates)
5. ✅ Loading states work correctly
6. ✅ Error handling gracefully handles failures
7. ✅ Both OpenAI and Anthropic providers work (test one)

## 📈 Next Steps (Sprint 3)

After confirming everything works:
- Calendar view for task scheduling
- Drag-and-drop task rescheduling
- Task completion workflow
- Progress tracking dashboard
- Analytics and insights

## 💡 Tips

1. **Start Small**: Test with simple, clear goals first
2. **Watch Costs**: Each AI generation costs API credits
3. **Compare Providers**: Try both OpenAI and Anthropic to see differences
4. **Iterate**: If tasks aren't good, the prompt can be refined
5. **Manual Override**: You can still create manual tasks alongside AI ones
