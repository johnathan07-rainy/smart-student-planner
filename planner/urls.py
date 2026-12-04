from django.urls import path

from . import views

app_name = "planner"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("notes/", views.notes_page, name="notes"),
    path("notes/<int:note_id>/edit/", views.note_edit, name="note-edit"),
    path("notes/<int:note_id>/summarise/", views.note_summarize, name="note-summarise"),
    path("tasks/", views.placeholder_page, {"page_title": "Tasks", "active_page": "tasks"}, name="tasks"),
    path("tasks/ai/", views.ai_task_preview, name="ai-task-preview"),
    path("tasks/ai/confirm/", views.ai_task_confirm, name="ai-task-confirm"),
    path("planner/", views.placeholder_page, {"page_title": "Planner", "active_page": "planner"}, name="planner"),
    path("settings/", views.placeholder_page, {"page_title": "Settings", "active_page": "settings"}, name="settings"),
    path("todos/create/", views.todo_create, name="todo-create"),
    path("todos/<int:todo_id>/edit/", views.todo_edit, name="todo-edit"),
    path("todos/<int:todo_id>/toggle/", views.todo_toggle, name="todo-toggle"),
]
