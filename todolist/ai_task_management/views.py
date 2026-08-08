import openai
from chat.models import ChatAIMessage
from google import generativeai  # Note the capital 'C' in Client
import os

_gemini_api_key = os.environ.get('GEMINI_API_KEY', '').strip()
if _gemini_api_key:
    generativeai.configure(api_key=_gemini_api_key)


def _gemini_model(model_name='gemini-2.5-flash'):
    if not _gemini_api_key:
        raise RuntimeError('GEMINI_API_KEY is not configured')
    return generativeai.GenerativeModel(model_name)

def generate_ai_response(task_id, user_message):
    # Fetch recent chat history for context (limit to last N messages if needed)
    chat_history = ChatAIMessage.objects.filter(task_id=task_id).order_by('-timestamp')[:10][::-1]


    # Format conversation history for the AI model
    conversation = [
        {"role": "system", "content": "You are an AI assistant."}
    ]
    
    for message in chat_history:
        role = "user" if message.sender == "User" else "assistant"
        conversation.append({"role": role, "content": message.message})

    # Add the user's latest message
    conversation.append({"role": "user", "content": user_message})

    prompt = f"Provide a step-by-step procedure to accomplish the task '{conversation}"

    response = _gemini_model().generate_content(
        prompt
    )

    # Extract AI response text
    ai_response = (response.text or "").strip()
    if not ai_response:
        ai_response = "I could not generate AI output right now. Please try again shortly."
    

    return ai_response



    
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt
from task.models import Task
from notes_app.models import TaskNotes  # Assuming you have a Note model related to the task
from chat.models import ChatAIMessage
from notes_app.forms import TaskNoteForm

@csrf_exempt
def ai_taskmanagement_view(request, task_id):
    print("ai task manegement")
    task = get_object_or_404(Task, id=task_id)
    print(task.id,"these is task id")
    messages = ChatAIMessage.objects.filter(task_id=task_id).order_by('timestamp')
    notes_form = TaskNoteForm()

    # Fetch all notes associated with this task
    notes = TaskNotes.objects.filter(task=task)  # Assuming your notes are related to the task

    if request.method == 'POST':
        user_message = request.POST.get('user_message')
        print(user_message)
        
        # Save user message to database
        if user_message:
            ChatAIMessage.objects.create(task_id=task_id, sender="User", message=user_message)

            # Mock AI Response
            ai_response = generate_ai_response(task_id, user_message)
            print(ai_response)
            ChatAIMessage.objects.create(task_id=task_id, sender="AI", message=ai_response)

        return redirect('ai_task_management', task_id=task.id)

    # For debugging: print all messages
    for message in messages:
        print(message)


   

    # Render the template and pass the notes as well
    return render(request, 'ai_task_management.html', {
        'task': task,
        'procedure': task.procedure,
        'messages': messages,
        'notes': notes,  # Pass notes to the template
        'notes_form': notes_form
    })


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt  # Add this import
from django.shortcuts import get_object_or_404
from task.models import Task
# from chat.models import ChatAIMessage
import json

@csrf_exempt
def chat_ai_view(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if request.method == 'POST':
        # Parse the JSON data from the request
        data = json.loads(request.body)
        user_message = data.get('user_message')

        if user_message:
            # Save user message to the database
            ChatAIMessage.objects.create(task_id=task_id, sender="User", message=user_message)

            # Generate AI response
            ai_response = generate_ai_response(task_id, user_message)

            # Save AI response to the database
            ChatAIMessage.objects.create(task_id=task_id, sender="AI", message=ai_response)

            # Return the AI response as JSON
            return JsonResponse({
                'status': 'success',
                'ai_response': ai_response
            })

    elif request.method == 'GET':
        # Fetch all messages for the task
        messages = ChatAIMessage.objects.filter(task_id=task_id).order_by('timestamp')
        messages_list = [
            {
                'sender': message.sender,
                'message': message.message,
                'timestamp': message.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            }
            for message in messages
        ]
        return JsonResponse(messages_list, safe=False)

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})




import google.generativeai as genai
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET
from task.models import Task, SubTask
import re
from django.core.cache import cache
from django.utils import timezone
from django.views.decorators.http import require_http_methods
import hashlib
import time

import google.generativeai as genai
from .models import AIGenerationJob, AIGenerationLog

if _gemini_api_key:
    genai.configure(api_key=_gemini_api_key)


def _ai_flags():
    return getattr(settings, "AI_FEATURE_FLAGS", {})


def _prompt_hash(prompt):
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def _task_context_block(task):
    due = task.due_date.isoformat() if task.due_date else "no strict due date"
    existing = list(task.subtasks.values_list("title", flat=True)[:8])
    existing_text = "; ".join(existing) if existing else "none"
    return (
        f"Task title: {task.title}\n"
        f"Priority: {task.priority}\n"
        f"Due date: {due}\n"
        f"Current subtasks: {existing_text}\n"
    )


def _fallback_subtask_titles(task):
    task_title = task.title
    safe_title = (task_title or "this task").strip()
    lower_title = safe_title.lower()

    if "book" in lower_title or "read" in lower_title:
        return [
            f"Define reading goal and outcome for {safe_title}",
            f"Choose chapter and mark key pages for {safe_title}",
            f"Run one 15-minute focused reading sprint",
            f"Capture 3 key takeaways from reading",
            f"Plan next reading slot and checkpoint",
        ]

    if "devops" in lower_title:
        return [
            "Map topic to CI/CD, containerization, and orchestration basics",
            "Review one production deployment flow end-to-end",
            "Practice one Kubernetes troubleshooting scenario",
            "Create quick notes for observability and rollback patterns",
            "Summarize interview-ready explanations in your own words",
        ]

    return [
        f"Clarify the exact outcome for {safe_title}",
        f"Break {safe_title} into small executable steps",
        f"Prepare the resources required for {safe_title}",
        f"Execute the first focused work session for {safe_title}",
        f"Review progress and define the next improvement step",
    ]


def _clean_subtask_line(line):
    cleaned = re.sub(r"^\s*\d+[.)]\s*", "", line)
    cleaned = re.sub(r"^[-•*]\s*", "", cleaned)
    cleaned = cleaned.replace('"', '').strip()
    return cleaned


def _score_subtask_quality(items):
    if not items:
        return 0.0

    actionable = 0
    unique_tokens = set()
    verbs = {
        "define", "create", "review", "plan", "execute", "break", "prepare", "measure",
        "document", "test", "deploy", "monitor", "practice", "summarize", "analyze",
    }

    for title in items:
        lower = title.lower()
        if any(v in lower for v in verbs):
            actionable += 1
        for token in re.findall(r"[a-zA-Z]+", lower):
            if len(token) > 3:
                unique_tokens.add(token)

    action_score = actionable / len(items)
    diversity_score = min(len(unique_tokens) / 40, 1)
    length_score = min(sum(len(i.split()) for i in items) / (len(items) * 8), 1)
    score = (action_score * 0.45) + (diversity_score * 0.35) + (length_score * 0.20)
    return round(score * 100, 2)


def _generate_with_retry(prompt, retries=2):
    model = genai.GenerativeModel('gemini-2.5-flash')
    last_exc = None
    for attempt in range(retries + 1):
        try:
            response = model.generate_content(prompt)
            return (getattr(response, "text", "") or "").strip(), attempt
        except Exception as exc:
            last_exc = exc
            continue
    raise last_exc


def _build_subtasks_for_task(task):
    flags = _ai_flags()
    started = time.monotonic()

    existing_titles = {
        title.strip().lower()
        for title in task.subtasks.values_list("title", flat=True)
        if title
    }
    created_subtasks = []
    retries_used = 0
    used_cache = False
    used_fallback = False

    context_block = _task_context_block(task) if flags.get("ENABLE_CONTEXT_AWARE_PROMPTS", True) else ""
    prompt = (
        f"{context_block}\n"
        f"Generate creative and practical subtasks for this task.\n"
        f"Rules:\n"
        f"1) One subtask per line\n"
        f"2) No numbering and no markdown\n"
        f"3) Action-oriented and achievable\n"
        f"4) Return exactly 5 lines\n"
    )

    prompt_hash = _prompt_hash(prompt)
    cache_key = f"ai_subtasks:{task.id}:{prompt_hash}"
    raw_lines = []

    if flags.get("ENABLE_AI_CACHE", True):
        cached = cache.get(cache_key)
        if cached:
            used_cache = True
            raw_lines = cached

    if not raw_lines:
        try:
            text, retries_used = _generate_with_retry(prompt, retries=2)
            raw_lines = [line.strip() for line in text.splitlines() if line.strip()]
            if flags.get("ENABLE_AI_CACHE", True) and raw_lines:
                cache.set(cache_key, raw_lines, timeout=900)
        except Exception as exc:
            print(f"Error generating AI subtasks: {exc}")

    def create_if_missing(candidate_title):
        normalized = candidate_title.strip().lower()
        if not normalized or normalized in existing_titles:
            return None
        subtask = SubTask.objects.create(
            task=task,
            title=candidate_title.strip(),
            completed=False,
        )
        existing_titles.add(normalized)
        return subtask

    for line in raw_lines:
        clean_line = _clean_subtask_line(line)
        if clean_line and len(clean_line.split()) >= 3:
            subtask = create_if_missing(clean_line)
            if subtask:
                created_subtasks.append(subtask)
        if len(created_subtasks) >= 5:
            break

    if not created_subtasks and flags.get("ENABLE_SMART_FALLBACK", True):
        used_fallback = True
        for title in _fallback_subtask_titles(task):
            subtask = create_if_missing(title)
            if subtask:
                created_subtasks.append(subtask)
            if len(created_subtasks) >= 5:
                break

    quality_score = _score_subtask_quality([s.title for s in created_subtasks]) if flags.get("ENABLE_QUALITY_SCORING", True) else 0
    latency_ms = int((time.monotonic() - started) * 1000)

    explainability = {
        "context_aware": flags.get("ENABLE_CONTEXT_AWARE_PROMPTS", True),
        "used_cache": used_cache,
        "used_fallback": used_fallback,
        "retries": retries_used,
        "quality_score": quality_score,
        "priority_considered": task.priority,
    }

    AIGenerationLog.objects.create(
        task=task,
        feature="subtasks",
        prompt_hash=prompt_hash,
        latency_ms=latency_ms,
        used_cache=used_cache,
        used_fallback=used_fallback,
        retries=retries_used,
        success=bool(created_subtasks),
        quality_score=quality_score,
        explainability=explainability,
        output_count=len(created_subtasks),
    )

    return {
        "subtasks": created_subtasks,
        "quality_score": quality_score,
        "explainability": explainability,
        "latency_ms": latency_ms,
        "prompt_hash": prompt_hash,
    }

def generate_ai_subtasks(task):
    """
    Generate AI-powered subtasks for a given task.
    Returns a list of created SubTask objects.
    """
    result = _build_subtasks_for_task(task)
    return result["subtasks"]

@require_GET
@csrf_exempt
def ai_subtask_suggestions(request, task_id):
    try:
        task = Task.objects.get(pk=task_id)
    except Task.DoesNotExist:
        return JsonResponse({"error": "Task not found"}, status=404)

    result = _build_subtasks_for_task(task)
    created_subtasks = result["subtasks"]

    if not created_subtasks:
        created_subtasks = list(task.subtasks.order_by("-id")[:5])
    
    response_data = [{
        "id": subtask.id,
        "title": subtask.title
    } for subtask in created_subtasks]

    return JsonResponse({
        "success": True, 
        "subtasks": response_data,
        "message": f"Prepared {len(created_subtasks)} subtask suggestions for your task!",
        "quality_check": "Each subtask designed to maintain interest",
        "quality_score": result.get("quality_score", 0),
        "explainability": result.get("explainability", {}),
        "latency_ms": result.get("latency_ms", 0),
        "advanced_mode": True,
    })


@require_http_methods(["POST"])
@csrf_exempt
def ai_enqueue_subtask_job(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    job = AIGenerationJob.objects.create(task=task, feature="subtasks", status="queued", payload={})

    try:
        job.status = "processing"
        job.save(update_fields=["status", "updated_at"])
        result = _build_subtasks_for_task(task)
        job.result = {
            "subtask_ids": [subtask.id for subtask in result["subtasks"]],
            "quality_score": result.get("quality_score", 0),
            "explainability": result.get("explainability", {}),
        }
        job.status = "completed"
        job.save(update_fields=["result", "status", "updated_at"])
    except Exception as exc:
        job.status = "failed"
        job.error = str(exc)
        job.save(update_fields=["status", "error", "updated_at"])

    return JsonResponse({"success": True, "job_id": job.id, "status": job.status})


@require_GET
@csrf_exempt
def ai_job_status(request, job_id):
    job = get_object_or_404(AIGenerationJob, id=job_id)
    return JsonResponse(
        {
            "success": True,
            "job_id": job.id,
            "status": job.status,
            "feature": job.feature,
            "result": job.result,
            "error": job.error,
            "updated_at": job.updated_at.isoformat(),
        }
    )


@require_GET
@csrf_exempt
def ai_generation_dashboard(request):
    logs = AIGenerationLog.objects.all()[:200]
    total = logs.count()
    success_count = logs.filter(success=True).count()
    fallback_count = logs.filter(used_fallback=True).count()
    cache_hits = logs.filter(used_cache=True).count()

    avg_latency = round(sum(log.latency_ms for log in logs) / total, 2) if total else 0
    avg_quality = round(sum(float(log.quality_score) for log in logs) / total, 2) if total else 0

    return JsonResponse(
        {
            "success": True,
            "summary": {
                "total_requests": total,
                "success_rate": round((success_count / total) * 100, 2) if total else 0,
                "fallback_rate": round((fallback_count / total) * 100, 2) if total else 0,
                "cache_hit_rate": round((cache_hits / total) * 100, 2) if total else 0,
                "avg_latency_ms": avg_latency,
                "avg_quality_score": avg_quality,
            },
            "feature_flags": _ai_flags(),
        }
    )


@require_GET
@csrf_exempt
def ai_progress_analytics(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    subtasks = task.subtasks.all()
    microtasks = Microtask.objects.filter(task=task)

    total_subtasks = subtasks.count()
    completed_subtasks = subtasks.filter(completed=True).count()
    total_microtasks = microtasks.count()
    completed_microtasks = microtasks.filter(completed=True).count()

    return JsonResponse(
        {
            "success": True,
            "task_id": task.id,
            "analytics": {
                "subtasks_total": total_subtasks,
                "subtasks_completed": completed_subtasks,
                "subtasks_progress_pct": round((completed_subtasks / total_subtasks) * 100, 2) if total_subtasks else 0,
                "microtasks_total": total_microtasks,
                "microtasks_completed": completed_microtasks,
                "microtasks_progress_pct": round((completed_microtasks / total_microtasks) * 100, 2) if total_microtasks else 0,
            },
        }
    )


@require_GET
@csrf_exempt
def ai_study_plan(request, task_id):
    if not _ai_flags().get("ENABLE_STUDY_PLAN_MODE", True):
        return JsonResponse({"success": False, "message": "Study plan mode is disabled"}, status=403)

    task = get_object_or_404(Task, id=task_id)
    subtasks = list(task.subtasks.values_list("title", flat=True)[:5])
    if not subtasks:
        subtasks = _fallback_subtask_titles(task)

    blocks = []
    for idx, title in enumerate(subtasks, start=1):
        blocks.append(
            {
                "block": idx,
                "focus_minutes": 25,
                "break_minutes": 5,
                "objective": title,
            }
        )

    AIGenerationLog.objects.create(
        task=task,
        feature="study_plan",
        prompt_hash="study-plan-local",
        latency_ms=1,
        used_cache=False,
        used_fallback=False,
        retries=0,
        success=True,
        quality_score=90,
        explainability={"method": "deterministic-pomodoro-builder"},
        output_count=len(blocks),
    )

    return JsonResponse(
        {
            "success": True,
            "task": task.title,
            "mode": "study_plan",
            "blocks": blocks,
            "recommendation": "Follow the blocks sequentially and review after each second block.",
        }
    )







from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from task.models import Task,  SubTask 
from .models import Microtask
from django.views.decorators.http import require_http_methods
import json


def microtask_page(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    return render(request, "microtasks.html", {"task": task})

def get_microtasks(request, task_id):
    microtasks = Microtask.objects.filter(task_id=task_id).values("id", "title", "completed")
    return JsonResponse(list(microtasks), safe=False)

@csrf_exempt
def add_microtask(request, task_id):
    data = json.loads(request.body)
    title = data.get("title", "")
    if title:
        Microtask.objects.create(task_id=task_id, title=title)
        return JsonResponse({"status": "ok"})
    return JsonResponse({"error": "Title required"}, status=400)

@csrf_exempt
def toggle_microtask(request, microtask_id):
    microtask = get_object_or_404(Microtask, id=microtask_id)
    microtask.completed = not microtask.completed
    microtask.save()
    return JsonResponse({"status": "ok"})

@csrf_exempt
def delete_microtask(request, microtask_id):
    microtask = get_object_or_404(Microtask, id=microtask_id)
    microtask.delete()
    return JsonResponse({"status": "deleted"})

@csrf_exempt
def update_microtask(request, microtask_id):
    data = json.loads(request.body)
    title = data.get("title", "")
    if not title:
        return JsonResponse({"error": "Title required"}, status=400)
    microtask = get_object_or_404(Microtask, id=microtask_id)
    microtask.title = title
    microtask.save()
    return JsonResponse({"status": "updated"})

from chat.models import ChatAIMessage
from .models import Microtask
from task.models import Task, SubTask
from google import generativeai
from django.http import JsonResponse

from google import generativeai
from django.http import JsonResponse
from .models import Task, Microtask  # Ensure these are imported
from google import generativeai
from django.http import JsonResponse
from .models import Task, Microtask  # Ensure these are imported


from django.http import JsonResponse
from .models import Task, SubTask, Microtask
import google.generativeai as generativeai

def generate_microtasks_for_each_subtask(request, subtask_id):
    """
    Generate entertaining microtasks for each subtask of a given task using AI
    """
    try:
        subtask = SubTask.objects.select_related('task').get(id=subtask_id)
        task = subtask.task

        prompt = f"""
        I have a task titled: "{task.title}".
        One of its subtasks is: "{subtask.title}".

        Please generate 3-5 practical and actionable microtasks specifically for this subtask.
        Return only one microtask per line with no numbering prefix and no markdown.
        """

        generated_titles = []
        try:
            response = _gemini_model().generate_content(prompt)
            raw_text = (getattr(response, 'text', '') or '').strip()
            parsed_titles = [
                re.sub(r"^\s*(\d+[.)]|[-•*])\s*", "", line).strip()
                for line in raw_text.split("\n")
                if line.strip()
            ]
            generated_titles = [title for title in parsed_titles if len(title.split()) >= 2]
        except Exception as e:
            print(f"Error generating AI microtasks for subtask {subtask.id}: {e}")

        if not generated_titles:
            generated_titles = [
                f"Set a 10 minute timer for {subtask.title}",
                f"Write 3 key points to cover in {subtask.title}",
                f"Complete one focused mini-session for {subtask.title}",
            ]

        # Cap and de-duplicate in-memory first
        normalized_seen = set()
        cleaned_titles = []
        for title in generated_titles:
            normalized = title.strip().lower()
            if normalized and normalized not in normalized_seen:
                normalized_seen.add(normalized)
                cleaned_titles.append(title.strip())
            if len(cleaned_titles) >= 5:
                break

        created_microtasks = []
        created_microtask_items = []
        for title in cleaned_titles:
            microtask, _ = Microtask.objects.get_or_create(
                task=task,
                subtask=subtask,
                title=title,
                defaults={"completed": False},
            )
            created_microtasks.append(microtask.title)
            created_microtask_items.append(
                {
                    "id": microtask.id,
                    "title": microtask.title,
                    "completed": microtask.completed,
                }
            )

        all_microtasks = {subtask.title: created_microtasks}
        all_microtask_items = {subtask.title: created_microtask_items}

        return JsonResponse({
            'status': 'success',
            'generated_microtasks': all_microtasks,
            'generated_microtask_items': all_microtask_items,
            'message': 'Microtasks generated successfully!'
        })

    except SubTask.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': f'SubTask with id {subtask_id} does not exist'
        }, status=404)

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)



from django.http import JsonResponse

from django.http import JsonResponse
from .models import Microtask  # Adjust if your model import path differs
import google.generativeai as generativeai

def get_microtask_instructions(request, microtask_id):
    try:
        microtask = Microtask.objects.select_related('subtask', 'task').get(id=microtask_id)
        task_title = microtask.task.title
        subtask_title = microtask.subtask.title
        microtask_title = microtask.title

        prompt = f"""
        I am working on a task titled: "{task_title}".
        One of its subtasks is: "{subtask_title}".
        I need to complete the following microtask: "{microtask_title}".

        Please provide a clear, step-by-step list of instructions (3 to 7 steps) that would help someone execute this microtask effectively.
        Each step should be practical and actionable. Do not return anything other than the steps.
        """

        response = _gemini_model().generate_content(prompt)
        raw_text = response.text.strip()

        instructions = [
            line.strip("- ").strip()
            for line in raw_text.split("\n")
            if line.strip()
        ]

        return JsonResponse({'instructions': instructions})

    except Microtask.DoesNotExist:
        return JsonResponse({
            'error': 'Microtask not found.'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'error': str(e)
        }, status=500)

