import calendar
import platform
import secrets
from datetime import date
from urllib.parse import urlencode

import django
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Count, Q
from django.utils import timezone
from django.views.decorators.http import require_POST

from .ai_tasks import AiNoteSummaryError, AiTaskError, extract_task_details, summarize_note
from .forms import AiTaskDescriptionForm, NoteForm, TodoForm
from .models import Note, Todo


AI_TASK_PREVIEW_MAX_AGE_SECONDS = 30 * 60


@require_POST
def todo_create(request):
    form = TodoForm(request.POST)
    if form.is_valid():
        form.save()
        if request.POST.get("return_to") == "tasks":
            return redirect("planner:tasks")
        return redirect("planner:dashboard")

    if request.POST.get("return_to") == "tasks":
        return tasks_page(request, todo_create_form=form)
    return dashboard(request, todo_create_form=form)


@require_POST
def todo_edit(request, todo_id):
    todo = get_object_or_404(Todo, pk=todo_id)
    form = TodoForm(request.POST, instance=todo)
    if form.is_valid():
        form.save()
        if request.POST.get("return_to") == "tasks":
            return redirect("planner:tasks")
        return redirect("planner:dashboard")

    if request.POST.get("return_to") == "tasks":
        return tasks_page(request, todo_edit_id=todo_id, todo_edit_form=form)
    return dashboard(request, todo_edit_id=todo_id, todo_edit_form=form)


@require_POST
def todo_toggle(request, todo_id):
    todo = get_object_or_404(Todo, pk=todo_id)
    todo.completed = not todo.completed
    todo.save(update_fields=["completed"])
    if request.POST.get("return_to") == "tasks":
        return redirect("planner:tasks")
    return redirect("planner:dashboard")


def dashboard(request, todo_create_form=None, todo_edit_id=None, todo_edit_form=None):
    if request.method == "POST" and todo_create_form is None and todo_edit_form is None:
        form = NoteForm(request.POST)
        if form.is_valid():
            form.save()
            course_name = form.cleaned_data["course_name"].strip()
            if course_name:
                return redirect(f"/?{urlencode({'course': course_name})}")
            return redirect("/")
    else:
        form = NoteForm()

    if todo_create_form is None:
        todo_create_form = TodoForm()

    course_name = request.GET.get("course", "").strip()
    notes = Note.objects.all().order_by("-created_at")
    if course_name:
        notes = notes.filter(course_name__iexact=course_name)
    notes = notes[:5]
    today = timezone.localdate()
    todos = list(Todo.objects.filter(completed=False).order_by("due_date", "-priority", "-created_at")[:6])
    completed_todos = list(Todo.objects.filter(completed=True).order_by("-created_at")[:4])
    for todo in todos + completed_todos:
        todo.edit_form = (
            todo_edit_form
            if todo_edit_id is not None and todo.pk == todo_edit_id
            else TodoForm(instance=todo)
        )

    counts = Note.objects.aggregate(total=Count("pk"))
    todo_counts = Todo.objects.aggregate(
        total=Count("pk"),
        completed_count=Count("pk", filter=Q(completed=True)),
        pending_count=Count("pk", filter=Q(completed=False)),
        upcoming_count=Count("pk", filter=Q(completed=False, due_date__gte=today)),
    )

    today_todos = list(Todo.objects.filter(due_date=today).order_by("completed", "-priority", "title"))
    upcoming_deadlines = list(
        Todo.objects.filter(completed=False, due_date__gte=today)
        .order_by("due_date", "-priority", "title")[:5]
    )
    calendar_rows = calendar.Calendar(firstweekday=calendar.MONDAY).monthdatescalendar(today.year, today.month)
    month_start = calendar_rows[0][0]
    month_end = calendar_rows[-1][-1]
    due_dates = {}
    for due_date in Todo.objects.filter(
        completed=False, due_date__range=(month_start, month_end)
    ).values_list("due_date", flat=True):
        due_dates[due_date] = due_dates.get(due_date, 0) + 1
    calendar_weeks = [[{
        "date": day,
        "is_current_month": day.month == today.month,
        "is_today": day == today,
        "task_count": due_dates.get(day, 0),
    } for day in week] for week in calendar_rows]

    return render(request, "planner/dashboard.html", {
        "form": form,
        "todo_create_form": todo_create_form,
        "notes": notes,
        "todos": todos,
        "completed_todos": completed_todos,
        "today_todos": today_todos,
        "upcoming_deadlines": upcoming_deadlines,
        "calendar_weeks": calendar_weeks,
        "today": today,
        "calendar_month": calendar.month_name[today.month],
        "calendar_month_value": today.strftime("%Y-%m"),
        "course_name": course_name,
        "todo_edit_form": todo_edit_form,
        "note_count": counts["total"],
        "todo_count": todo_counts["total"],
        "completed_todo_count": todo_counts["completed_count"],
        "pending_todo_count": todo_counts["pending_count"],
        "upcoming_deadline_count": todo_counts["upcoming_count"],
        "active_page": "dashboard",
    })


def notes_page(request, ai_summary=None, ai_summary_note_id=None, ai_summary_error=""):
    if request.method == "POST" and "title" in request.POST:
        form = NoteForm(request.POST)
        if form.is_valid():
            form.save()
            course_name = form.cleaned_data["course_name"].strip()
            if course_name:
                return redirect(f"/notes/?{urlencode({'course': course_name})}")
            return redirect("planner:notes")
    else:
        form = NoteForm()

    course_name = request.GET.get("course", request.POST.get("course", "")).strip()
    search_query = request.GET.get("q", request.POST.get("q", "")).strip()
    editing_note_id = None
    edit_form = None
    edit_value = request.GET.get("edit", "")
    if edit_value.isdigit():
        editing_note_id = int(edit_value)
        editing_note = get_object_or_404(Note, pk=editing_note_id)
        edit_form = NoteForm(instance=editing_note, prefix=f"note-{editing_note.pk}")

    notes = Note.objects.all().order_by("-created_at")
    if course_name:
        notes = notes.filter(course_name__iexact=course_name)
    if search_query:
        notes = notes.filter(
            Q(title__icontains=search_query)
            | Q(body__icontains=search_query)
            | Q(course_name__icontains=search_query)
        )

    return render(request, "planner/notes.html", {
        "form": form,
        "notes": notes,
        "course_name": course_name,
        "search_query": search_query,
        "note_count": Note.objects.count(),
        "editing_note_id": editing_note_id,
        "note_edit_form": edit_form,
        "ai_summary": ai_summary,
        "ai_summary_note_id": ai_summary_note_id,
        "ai_summary_error": ai_summary_error,
        "active_page": "notes",
    })


@require_POST
def note_summarize(request, note_id):
    note = get_object_or_404(Note, pk=note_id)
    try:
        summary = summarize_note(
            note.title,
            note.body,
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
        )
    except AiNoteSummaryError as exc:
        return notes_page(request, ai_summary_note_id=note.pk, ai_summary_error=str(exc))
    return notes_page(request, ai_summary=summary, ai_summary_note_id=note.pk)


@require_POST
def note_edit(request, note_id):
    note = get_object_or_404(Note, pk=note_id)
    form = NoteForm(request.POST, instance=note, prefix=f"note-{note.pk}")
    if form.is_valid():
        form.save()
        course_name = form.cleaned_data["course_name"].strip()
        if course_name:
            return redirect(f"/notes/?{urlencode({'course': course_name})}")
        return redirect("planner:notes")

    return notes_page_with_edit_errors(request, note, form)


def notes_page_with_edit_errors(request, note, edit_form):
    course_name = request.POST.get("course", "").strip()
    search_query = request.POST.get("q", "").strip()
    notes = Note.objects.all().order_by("-created_at")
    if course_name:
        notes = notes.filter(course_name__iexact=course_name)
    if search_query:
        notes = notes.filter(
            Q(title__icontains=search_query)
            | Q(body__icontains=search_query)
            | Q(course_name__icontains=search_query)
        )
    return render(request, "planner/notes.html", {
        "form": NoteForm(),
        "notes": notes,
        "course_name": course_name,
        "search_query": search_query,
        "note_count": Note.objects.count(),
        "editing_note_id": note.pk,
        "note_edit_form": edit_form,
        "active_page": "notes",
    })


def tasks_page(
    request,
    todo_create_form=None,
    todo_edit_id=None,
    todo_edit_form=None,
    ai_description_form=None,
    ai_preview_form=None,
    ai_draft_id="",
    ai_error="",
):
    if todo_create_form is None:
        todo_create_form = TodoForm()
    if ai_description_form is None:
        ai_description_form = AiTaskDescriptionForm()

    search_query = request.GET.get("q", "").strip()
    priority_filter = request.GET.get("priority", "all").lower()
    if priority_filter not in {"all", "high", "medium", "low"}:
        priority_filter = "all"
    status_filter = request.GET.get("status", "all").lower()
    if status_filter not in {"all", "open", "completed"}:
        status_filter = "all"

    all_todos = Todo.objects.all()
    today = timezone.localdate()
    counts = all_todos.aggregate(
        total=Count("pk"),
        pending=Count("pk", filter=Q(completed=False)),
        completed_count=Count("pk", filter=Q(completed=True)),
        overdue=Count("pk", filter=Q(completed=False, due_date__lt=today)),
    )

    todos = all_todos.order_by("completed", "due_date", "-created_at")
    if search_query:
        todos = todos.filter(Q(title__icontains=search_query) | Q(course_name__icontains=search_query))
    if status_filter == "open":
        todos = todos.filter(completed=False)
    elif status_filter == "completed":
        todos = todos.filter(completed=True)
    if priority_filter != "all":
        todos = todos.filter(priority=priority_filter)
    for todo in todos:
        if todo.completed:
            todo.due_state = "completed"
        elif todo.due_date is None:
            todo.due_state = "undated"
        elif todo.due_date < today:
            todo.due_state = "overdue"
        elif todo.due_date == today:
            todo.due_state = "today"
        else:
            todo.due_state = "upcoming"
        todo.edit_form = (
            todo_edit_form
            if todo_edit_id is not None and todo.pk == todo_edit_id
            else TodoForm(instance=todo)
        )

    todos = list(todos)
    pending_todos = [todo for todo in todos if not todo.completed]
    completed_todos = [todo for todo in todos if todo.completed]

    return render(request, "planner/tasks.html", {
        "todo_create_form": todo_create_form,
        "todo_edit_form": todo_edit_form,
        "ai_description_form": ai_description_form,
        "ai_preview_form": ai_preview_form,
        "ai_draft_id": ai_draft_id,
        "ai_error": ai_error,
        "pending_todos": pending_todos,
        "completed_todos": completed_todos,
        "filtered_task_count": len(todos),
        "search_query": search_query,
        "priority_filter": priority_filter,
        "status_filter": status_filter,
        "task_count": counts["total"],
        "pending_task_count": counts["pending"],
        "completed_task_count": counts["completed_count"],
        "overdue_task_count": counts["overdue"],
        "active_page": "tasks",
    })


@require_POST
def ai_task_preview(request):
    description_form = AiTaskDescriptionForm(request.POST)
    if not description_form.is_valid():
        return tasks_page(request, ai_description_form=description_form)

    description = description_form.cleaned_data["description"]
    try:
        task_details = extract_task_details(
            description,
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
            today=timezone.localdate(),
        )
    except AiTaskError as exc:
        return tasks_page(
            request,
            ai_description_form=description_form,
            ai_error=str(exc),
        )

    draft_id = secrets.token_urlsafe(24)
    request.session["ai_task_preview"] = {
        "id": draft_id,
        "created_at": timezone.now().timestamp(),
    }
    return tasks_page(
        request,
        ai_description_form=AiTaskDescriptionForm(initial={"description": description}),
        ai_preview_form=TodoForm(initial=task_details, prefix="ai-preview"),
        ai_draft_id=draft_id,
    )


@require_POST
def ai_task_confirm(request):
    preview = request.session.get("ai_task_preview")
    submitted_draft_id = request.POST.get("draft_id", "")
    preview_age = None
    if isinstance(preview, dict) and isinstance(preview.get("created_at"), (int, float)):
        preview_age = timezone.now().timestamp() - preview["created_at"]
    if (
        not isinstance(preview, dict)
        or not secrets.compare_digest(str(preview.get("id", "")), submitted_draft_id)
        or preview_age is None
        or preview_age < 0
        or preview_age > AI_TASK_PREVIEW_MAX_AGE_SECONDS
    ):
        request.session.pop("ai_task_preview", None)
        return tasks_page(
            request,
            ai_description_form=AiTaskDescriptionForm(initial={
                "description": request.POST.get("description", ""),
            }),
            ai_error="This task preview expired or is no longer available. Generate a new preview to continue.",
        )

    form = TodoForm(request.POST, prefix="ai-preview")
    if not form.is_valid():
        return tasks_page(
            request,
            ai_description_form=AiTaskDescriptionForm(initial={
                "description": request.POST.get("description", ""),
            }),
            ai_preview_form=form,
            ai_draft_id=submitted_draft_id,
            ai_error="Review the highlighted task details before confirming.",
        )

    form.save()
    request.session.pop("ai_task_preview", None)
    return redirect("planner:tasks")


def planner_page(request):
    today = timezone.localdate()
    month_value = request.GET.get("month", "")
    try:
        year, month = (int(part) for part in month_value.split("-", 1))
        if month < 1 or month > 12:
            raise ValueError
    except (ValueError, TypeError):
        year, month = today.year, today.month

    calendar_rows = calendar.Calendar(firstweekday=calendar.MONDAY).monthdatescalendar(year, month)
    grid_start = calendar_rows[0][0]
    grid_end = calendar_rows[-1][-1]
    selected_value = request.GET.get("selected", "")
    try:
        selected_date = date.fromisoformat(selected_value)
    except (ValueError, TypeError):
        selected_date = today if (year, month) == (today.year, today.month) else date(year, month, 1)

    due_todos = list(
        Todo.objects.filter(due_date__range=(grid_start, grid_end))
        .order_by("due_date", "completed", "-priority", "title")
    )
    todos_by_date = {}
    for todo in due_todos:
        todos_by_date.setdefault(todo.due_date, []).append(todo)

    weeks = []
    for row in calendar_rows:
        weeks.append([{
            "date": day,
            "is_current_month": day.month == month,
            "is_today": day == today,
            "is_selected": day == selected_date,
            "todos": todos_by_date.get(day, []),
        } for day in row])

    selected_todos = list(Todo.objects.filter(due_date=selected_date).order_by("completed", "-priority", "title"))
    overdue_todos = list(Todo.objects.filter(completed=False, due_date__lt=today).order_by("due_date", "-priority"))
    today_todos = list(Todo.objects.filter(completed=False, due_date=today).order_by("completed", "-priority", "title"))
    upcoming_todos = list(Todo.objects.filter(completed=False, due_date__gt=today).order_by("due_date", "-priority", "title")[:8])
    undated_todos = list(Todo.objects.filter(due_date__isnull=True).order_by("completed", "-priority", "title")[:8])

    previous_month = date(year - (month == 1), 12 if month == 1 else month - 1, 1)
    next_month = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    selected_day = min(selected_date.day, calendar.monthrange(previous_month.year, previous_month.month)[1])
    previous_selected = date(previous_month.year, previous_month.month, selected_day)
    selected_day = min(selected_date.day, calendar.monthrange(next_month.year, next_month.month)[1])
    next_selected = date(next_month.year, next_month.month, selected_day)

    return render(request, "planner/planner.html", {
        "year": year,
        "month": month,
        "month_name": calendar.month_name[month],
        "month_value": f"{year:04d}-{month:02d}",
        "weeks": weeks,
        "today": today,
        "selected_date": selected_date,
        "selected_todos": selected_todos,
        "overdue_todos": overdue_todos,
        "today_todos": today_todos,
        "upcoming_todos": upcoming_todos,
        "undated_todos": undated_todos,
        "previous_month": previous_month.strftime("%Y-%m"),
        "previous_selected": previous_selected.isoformat(),
        "next_month": next_month.strftime("%Y-%m"),
        "next_selected": next_selected.isoformat(),
        "active_page": "planner",
    })


def settings_page(request):
    return render(request, "planner/settings.html", {
        "active_page": "settings",
        "django_version": django.get_version(),
        "python_version": platform.python_version(),
    })


def placeholder_page(request, page_title, active_page):
    if active_page == "tasks":
        return tasks_page(request)
    if active_page == "planner":
        return planner_page(request)
    if active_page == "settings":
        return settings_page(request)
    return render(request, "planner/placeholder.html", {
        "page_title": page_title,
        "active_page": active_page,
    })
