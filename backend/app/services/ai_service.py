from typing import List, Dict, Any
from openai import AsyncOpenAI
import anthropic
from datetime import datetime, timedelta, time
from app.core.config import settings


class AIService:
    """Service for AI-powered task generation and analysis"""
    
    def __init__(self):
        self.provider = settings.ai_provider.lower()
        
        if self.provider == "openai":
            self.openai_client = AsyncOpenAI(api_key=settings.openai_api_key)
        elif self.provider == "anthropic":
            self.anthropic_client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        elif self.provider == "github":
            # Configure OpenAI SDK to use GitHub Models endpoint
            self.openai_client = AsyncOpenAI(
                api_key=settings.github_token,
                base_url="https://models.inference.ai.azure.com"
            )
            self.github_model = settings.github_model
    
    async def generate_tasks_from_goal(
        self, 
        goal_title: str, 
        goal_description: str, 
        goal_category: str,
        goal_deadline: datetime = None,
        goal_priority: int = 3,
        target_date: datetime = None
    ) -> List[Dict[str, Any]]:
        """
        Generate actionable tasks from a goal using AI
        
        Returns a list of task dictionaries with:
        - title: Task name
        - description: Task details
        - estimated_duration_minutes: Time estimate
        - priority: Task priority (1-5)
        - due_date: When to complete it (target_date if provided, or within next 7 days)
        
        Args:
            target_date: Optional specific date to generate tasks for. If None, spreads across week.
        """
        
        # Build the prompt
        prompt = self._build_task_generation_prompt(
            goal_title, goal_description, goal_category, goal_deadline, goal_priority, target_date
        )
        
        # Call the appropriate AI provider
        if self.provider == "openai":
            return await self._generate_with_openai(prompt, target_date)
        elif self.provider == "anthropic":
            return await self._generate_with_anthropic(prompt, target_date)
        elif self.provider == "github":
            return await self._generate_with_github(prompt, target_date)
        else:
            raise ValueError(f"Unsupported AI provider: {self.provider}")
    
    def _build_task_generation_prompt(
        self, 
        title: str, 
        description: str, 
        category: str,
        deadline: datetime = None,
        priority: int = 3,
        target_date: datetime = None
    ) -> str:
        """Build a detailed prompt for task generation"""
        
        today = datetime.utcnow().date()
        deadline_str = f"Deadline: {deadline.strftime('%Y-%m-%d')}" if deadline else "No specific deadline"
        
        # If target_date is provided, focus on that specific day
        if target_date:
            target_date_obj = target_date.date() if isinstance(target_date, datetime) else target_date
            work_start = settings.work_day_start_hour
            work_end = settings.work_day_end_hour
            
            prompt = f"""You are a time management expert. Generate specific, actionable tasks for a selected day based on the following goal.

Goal Title: {title}
Description: {description}
Category: {category}
Priority: {priority}/5
{deadline_str}

TARGET DATE: {target_date_obj.strftime('%Y-%m-%d')} ({target_date_obj.strftime('%A')})
WORK DAY: {work_start}:00 - {work_end}:00

IMPORTANT CONSTRAINTS:
- Generate tasks ONLY for {target_date_obj.strftime('%Y-%m-%d')}
- Create 3-6 focused tasks that fit within a single day
- Schedule ALL tasks within the work day ({work_start}:00 to {work_end}:00)
- All tasks should be achievable within the target day
- Balance task duration and priorities appropriately
- Tasks should contribute to progressing this goal
- Tasks should NOT overlap in time
- Include proper scheduling with start and end times

For each task, provide:
1. A clear, action-oriented title (start with a verb)
2. A brief description of what needs to be done
3. Estimated time in minutes (be realistic, 30-120 min range)
4. Priority level (1-5, where 5 is highest)
5. Start time in HH:MM format (within {work_start}:00 - {work_end}:00)
6. End time in HH:MM format (within {work_start}:00 - {work_end}:00)

Format your response as a JSON array of task objects with these exact fields:
[
  {{
    "title": "Task title starting with action verb",
    "description": "Detailed description of what to do",
    "estimated_duration_minutes": 60,
    "priority": 4,
    "start_time": "09:00",
    "end_time": "10:00"
  }}
]

Return ONLY the JSON array, no additional text."""
        else:
            # Original week-based generation for backward compatibility
            week_end = today + timedelta(days=6)
            prompt = f"""You are a time management expert. Analyze the following goal and break it down into specific, actionable tasks that fit within the next week.

Goal Title: {title}
Description: {description}
Category: {category}
Priority: {priority}/5
{deadline_str}

IMPORTANT CONSTRAINTS:
- Generate tasks ONLY for the next 7 days (from {today} to {week_end})
- Distribute tasks across all 7 days to fill the schedule
- Create approximately 5-10 tasks total
- Each day should have at least one task
- Make tasks specific and achievable within the timeframe

For each task, provide:
1. A clear, action-oriented title (start with a verb)
2. A brief description of what needs to be done
3. Estimated time in minutes (be realistic, 30-120 min range)
4. Priority level (1-5, where 5 is highest)
5. Suggested day offset (0-6, where 0 is today)

Format your response as a JSON array of task objects with these exact fields:
[
  {{
    "title": "Task title starting with action verb",
    "description": "Detailed description of what to do",
    "estimated_duration_minutes": 60,
    "priority": 4,
    "day_offset": 0
  }}
]

Return ONLY the JSON array, no additional text."""

        return prompt
    
    async def _generate_with_openai(self, prompt: str, target_date: datetime = None) -> List[Dict[str, Any]]:
        """Generate tasks using OpenAI API"""
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a helpful time management assistant that generates actionable task lists. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content.strip()
            
            # Parse JSON response
            import json
            tasks = json.loads(content)
            
            # Add metadata and calculate due dates
            return self._process_generated_tasks(tasks, target_date)
            
        except Exception as e:
            print(f"OpenAI API error: {e}")
            # Return fallback tasks
            return self._generate_fallback_tasks()
    
    async def _generate_with_anthropic(self, prompt: str, target_date: datetime = None) -> List[Dict[str, Any]]:
        """Generate tasks using Anthropic Claude API"""
        try:
            message = await self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1500,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            content = message.content[0].text.strip()
            
            # Parse JSON response
            import json
            tasks = json.loads(content)
            
            # Add metadata and calculate due dates
            return self._process_generated_tasks(tasks, target_date)
            
        except Exception as e:
            print(f"Anthropic API error: {e}")
            return self._generate_fallback_tasks()
    
    async def _generate_with_github(self, prompt: str, target_date: datetime = None) -> List[Dict[str, Any]]:
        """Generate tasks using GitHub Models (FREE with GitHub account)"""
        try:
            print(f"[DEBUG] Using GitHub Models with model: {self.github_model}")
            print(f"[DEBUG] API Key present: {bool(settings.github_token)}")
            
            response = await self.openai_client.chat.completions.create(
                model=self.github_model,  # gpt-4o, gpt-4o-mini, etc.
                messages=[
                    {"role": "system", "content": "You are a helpful time management assistant that generates actionable task lists. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content.strip()
            print(f"[DEBUG] AI Response received: {content[:100]}...")
            
            # Parse JSON response
            import json
            tasks = json.loads(content)
            print(f"[DEBUG] Parsed {len(tasks)} tasks")
            
            # Add metadata and calculate due dates
            return self._process_generated_tasks(tasks, target_date)
            
        except Exception as e:
            print(f"[ERROR] GitHub Models API error: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            # Return fallback tasks
            return self._generate_fallback_tasks()
    
    def _process_generated_tasks(self, tasks: List[Dict[str, Any]], target_date: datetime = None) -> List[Dict[str, Any]]:
        """Process and enhance generated tasks with due dates, times and metadata"""
        processed_tasks = []
        
        today = datetime.utcnow().date()
        
        for i, task in enumerate(tasks):
            # If target_date is provided, all tasks go to that date
            if target_date:
                target_date_obj = target_date.date() if isinstance(target_date, datetime) else target_date
                due_date = datetime.combine(target_date_obj, datetime.min.time())
                day_offset = (target_date_obj - today).days
            else:
                # Original week-based logic
                # Get day offset from task (0-6 for next 7 days)
                day_offset = task.get('day_offset', i % 7)
                # Clamp to 0-6 range to ensure within next week
                day_offset = max(0, min(6, day_offset))
                # Calculate due date
                due_date = datetime.combine(today + timedelta(days=day_offset), datetime.min.time())
            
            # Parse start_time and end_time if provided
            start_time = None
            end_time = None
            
            if 'start_time' in task and task['start_time']:
                try:
                    start_time = datetime.strptime(task['start_time'], '%H:%M').time()
                except (ValueError, TypeError):
                    start_time = None
            
            if 'end_time' in task and task['end_time']:
                try:
                    end_time = datetime.strptime(task['end_time'], '%H:%M').time()
                except (ValueError, TypeError):
                    end_time = None
            
            processed_task = {
                'title': task.get('title', f'Task {i + 1}'),
                'description': task.get('description', ''),
                'estimated_duration_minutes': task.get('estimated_duration_minutes', 60),
                'priority': task.get('priority', 3),
                'due_date': due_date.isoformat(),
                'start_time': start_time.isoformat() if start_time else None,
                'end_time': end_time.isoformat() if end_time else None,
                'ai_metadata': {
                    'generated_by': self.provider,
                    'day_offset': day_offset,
                    'generated_at': datetime.utcnow().isoformat()
                }
            }
            processed_tasks.append(processed_task)
        
        return processed_tasks
    
    def _generate_fallback_tasks(self) -> List[Dict[str, Any]]:
        """Generate basic fallback tasks when AI fails - spread across next week"""
        today = datetime.utcnow().date()
        
        return [
            {
                'title': 'Research and planning',
                'description': 'Gather information and create a detailed plan',
                'estimated_duration_minutes': 60,
                'priority': 4,
                'due_date': datetime.combine(today, datetime.min.time()).isoformat(),
                'ai_metadata': {'generated_by': 'fallback', 'day_offset': 0, 'generated_at': datetime.utcnow().isoformat()}
            },
            {
                'title': 'Setup and preparation',
                'description': 'Prepare all necessary resources and materials',
                'estimated_duration_minutes': 45,
                'priority': 4,
                'due_date': datetime.combine(today + timedelta(days=1), datetime.min.time()).isoformat(),
                'ai_metadata': {'generated_by': 'fallback', 'day_offset': 1, 'generated_at': datetime.utcnow().isoformat()}
            },
            {
                'title': 'Start implementation',
                'description': 'Begin working on the first actionable step',
                'estimated_duration_minutes': 90,
                'priority': 3,
                'due_date': datetime.combine(today + timedelta(days=2), datetime.min.time()).isoformat(),
                'ai_metadata': {'generated_by': 'fallback', 'day_offset': 2, 'generated_at': datetime.utcnow().isoformat()}
            },
            {
                'title': 'Continue progress',
                'description': 'Build on initial work and make steady progress',
                'estimated_duration_minutes': 75,
                'priority': 3,
                'due_date': datetime.combine(today + timedelta(days=3), datetime.min.time()).isoformat(),
                'ai_metadata': {'generated_by': 'fallback', 'day_offset': 3, 'generated_at': datetime.utcnow().isoformat()}
            },
            {
                'title': 'Testing and refinement',
                'description': 'Test the work and refine based on results',
                'estimated_duration_minutes': 60,
                'priority': 3,
                'due_date': datetime.combine(today + timedelta(days=4), datetime.min.time()).isoformat(),
                'ai_metadata': {'generated_by': 'fallback', 'day_offset': 4, 'generated_at': datetime.utcnow().isoformat()}
            },
            {
                'title': 'Final adjustments',
                'description': 'Make final tweaks and improvements',
                'estimated_duration_minutes': 45,
                'priority': 2,
                'due_date': datetime.combine(today + timedelta(days=5), datetime.min.time()).isoformat(),
                'ai_metadata': {'generated_by': 'fallback', 'day_offset': 5, 'generated_at': datetime.utcnow().isoformat()}
            },
            {
                'title': 'Review and wrap-up',
                'description': 'Assess what has been completed and document learnings',
                'estimated_duration_minutes': 30,
                'priority': 2,
                'due_date': datetime.combine(today + timedelta(days=6), datetime.min.time()).isoformat(),
                'ai_metadata': {'generated_by': 'fallback', 'day_offset': 6, 'generated_at': datetime.utcnow().isoformat()}
            }
        ]


# Singleton instance
ai_service = AIService()
