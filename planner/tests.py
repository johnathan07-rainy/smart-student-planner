import calendar
from datetime import date
from datetime import timedelta
from unittest.mock import patch

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .forms import TodoForm
from .models import Note, Todo


class NoteTests(TestCase):
    def test_valid_note_is_saved_and_appears_in_course_filter(self):
        response = self.client.post(reverse("planner:dashboard"), {
            "title": "Photosynthesis",
            "body": "Plants convert light into chemical energy.",
            "course_name": "Biology",
        })
        self.assertEqual(response.status_code, 302)
        self.client.post(reverse("planner:dashboard"), {
            "title": "Molecules",
            "body": "Atoms form molecules.",
            "course_name": "Chemistry",
        })

        response = self.client.get(reverse("planner:dashboard"), {"course": "Biology"})
        self.assertContains(response, "Photosynthesis")
        self.assertContains(response, "Plants convert light")
        self.assertNotContains(response, "Molecules")

    def test_blank_required_values_do_not_save_and_preserve_values(self):
        response = self.client.post(reverse("planner:dashboard"), {
            "title": "   ",
            "body": "\t",
            "course_name": "Chemistry",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Note.objects.exists())
        self.assertContains(response, "Enter a note title.")
        self.assertContains(response, "Enter the note body.")
        self.assertContains(response, 'value="Chemistry"')
        self.assertContains(response, 'aria-invalid="true"', count=2)
        self.assertContains(response, 'aria-describedby="title-error"')
        self.assertContains(response, 'aria-describedby="body-error"')
        self.assertContains(response, "invalid.focus()")

    def test_corrected_submission_saves(self):
        self.client.post(reverse("planner:dashboard"), {
            "title": " ",
            "body": " ",
            "course_name": "",
        })
        response = self.client.post(reverse("planner:dashboard"), {
            "title": "Algebra",
            "body": "Review quadratic equations.",
            "course_name": "",
        })
        self.assertEqual(response.status_code, 302)
        note = Note.objects.get()
        self.assertEqual(note.course_name, "")
        self.assertEqual(note.title, "Algebra")

    def test_saved_note_is_listed_on_startup(self):
        Note.objects.create(
            title="Restart note",
            body="This remains available.",
            course_name="History",
        )
        response = self.client.get(reverse("planner:dashboard"))
        self.assertContains(response, "Restart note")
        self.assertContains(response, "This remains available.")


class PageTests(TestCase):
    def test_dashboard_loads_with_active_navigation(self):
        response = self.client.get(reverse("planner:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "planner/dashboard.html")
        self.assertContains(response, 'data-current="dashboard"')
        self.assertContains(response, 'href="/" aria-current="page"')
        self.assertContains(response, "data-count=")

    def test_notes_page_loads_with_active_navigation(self):
        response = self.client.get(reverse("planner:notes"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "planner/notes.html")
        self.assertContains(response, 'data-current="notes"')
        self.assertContains(response, f'href="{reverse("planner:notes")}" aria-current="page"')

    def test_settings_page_shows_implemented_themes_and_application_details(self):
        response = self.client.get(reverse("planner:settings"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "planner/settings.html")
        self.assertContains(response, 'data-current="settings"')
        self.assertContains(response, f'href="{reverse("planner:settings")}" aria-current="page"')
        self.assertContains(response, "Morning")
        self.assertContains(response, "Afternoon")
        self.assertContains(response, "Evening")
        self.assertContains(response, "device's local time")
        self.assertContains(response, "Smart Student Planner")
        self.assertContains(response, "Django")
        self.assertContains(response, response.context["django_version"])
        self.assertContains(response, "SQLite")
        self.assertContains(response, f'Python {response.context["python_version"]}')
        self.assertContains(response, "theme.mjs")
        self.assertContains(response, 'id="theme-preference"')
        for theme in ("auto", "morning", "afternoon", "evening"):
            self.assertContains(response, f'value="{theme}"')
        self.assertNotContains(response, "<form")
        self.assertNotContains(response, 'type="checkbox"')

    def test_notes_page_shows_newest_first(self):
        older = Note.objects.create(title="Older note", body="First")
        newer = Note.objects.create(title="Newer note", body="Second")
        Note.objects.filter(pk=older.pk).update(created_at=timezone.now() - timedelta(days=2))
        Note.objects.filter(pk=newer.pk).update(created_at=timezone.now() - timedelta(days=1))

        response = self.client.get(reverse("planner:notes"))
        self.assertEqual([note.title for note in response.context["notes"]], ["Newer note", "Older note"])

    def test_notes_page_course_filter_is_case_insensitive(self):
        Note.objects.create(title="Biology note", body="Cells", course_name="Biology")
        Note.objects.create(title="Chemistry note", body="Atoms", course_name="Chemistry")

        response = self.client.get(reverse("planner:notes"), {"course": "bIoLoGy"})
        self.assertContains(response, "Biology note")
        self.assertNotContains(response, "Chemistry note")
        self.assertEqual(response.context["course_name"], "bIoLoGy")

    def test_notes_page_search_matches_saved_note_content(self):
        Note.objects.create(title="Lecture", body="Mitochondria produce cellular energy.", course_name="Biology")
        Note.objects.create(title="Lecture", body="Chemical bonds hold atoms together.", course_name="Chemistry")

        response = self.client.get(reverse("planner:notes"), {"q": "mitochondria"})
        self.assertContains(response, "Mitochondria produce cellular energy.")
        self.assertNotContains(response, "Chemical bonds hold atoms together.")
        self.assertEqual(response.context["note_count"], 2)

    def test_note_can_be_edited_without_changing_its_record(self):
        note = Note.objects.create(title="Old title", body="Old body", course_name="History")
        response = self.client.post(reverse("planner:note-edit", args=[note.pk]), {
            f"note-{note.pk}-title": "Updated title",
            f"note-{note.pk}-body": "Updated study details.",
            f"note-{note.pk}-course_name": "Modern history",
            "course": "",
            "q": "",
        })

        self.assertRedirects(response, f"{reverse('planner:notes')}?course=Modern+history")
        self.assertEqual(Note.objects.count(), 1)
        note.refresh_from_db()
        self.assertEqual((note.title, note.body, note.course_name),
                         ("Updated title", "Updated study details.", "Modern history"))

    def test_invalid_note_edit_preserves_saved_data_and_shows_errors(self):
        note = Note.objects.create(title="Keep this", body="Original content", course_name="Biology")
        response = self.client.post(reverse("planner:note-edit", args=[note.pk]), {
            f"note-{note.pk}-title": "  ",
            f"note-{note.pk}-body": "\t",
            f"note-{note.pk}-course_name": "Biology",
            "course": "",
            "q": "",
        })

        note.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual((note.title, note.body), ("Keep this", "Original content"))
        self.assertContains(response, "Enter a note title.")
        self.assertContains(response, "Enter the note body.")
        self.assertContains(response, "note-edit-title-error")
        self.assertContains(response, "invalid.focus()")

    def test_note_creation_from_notes_page_redirects_to_course_filter(self):
        response = self.client.post(reverse("planner:notes"), {
            "title": "Cell structure",
            "body": "Review the organelles.",
            "course_name": "Biology",
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/notes/?course=Biology")
        self.assertTrue(Note.objects.filter(title="Cell structure", course_name="Biology").exists())

    def test_notes_page_validation_preserves_values_and_displays_errors(self):
        response = self.client.post(reverse("planner:notes"), {
            "title": "  ",
            "body": "\t",
            "course_name": "History",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Note.objects.exists())
        self.assertContains(response, "Enter a note title.")
        self.assertContains(response, "Enter the note body.")
        self.assertContains(response, 'value="History"')
        self.assertContains(response, 'aria-invalid="true"', count=2)
        self.assertContains(response, "invalid.focus()")

    def test_sidebar_has_named_placeholder_destinations(self):
        response = self.client.get(reverse("planner:dashboard"))
        for route_name in ("planner:tasks", "planner:planner", "planner:settings"):
            self.assertContains(response, f'href="{reverse(route_name)}"')
        self.assertContains(response, "Soon", count=3)


class TodoTests(TestCase):
    def test_create_with_optional_values_and_list_after_restart(self):
        response = self.client.post(reverse("planner:todo-create"), {
            "title": "Review chapter",
            "course_name": "History",
            "due_date": "2026-12-10",
        })
        self.assertEqual(response.status_code, 302)
        todo = Todo.objects.get()
        self.assertEqual(todo.title, "Review chapter")
        self.assertEqual(todo.course_name, "History")
        self.assertEqual(todo.priority, Todo.Priority.MEDIUM)
        self.assertEqual(str(todo.due_date), "2026-12-10")

        blank_response = self.client.post(reverse("planner:todo-create"), {
            "title": "Blank optional values",
            "course_name": "",
            "due_date": "",
        })
        self.assertEqual(blank_response.status_code, 302)
        blank_todo = Todo.objects.get(title="Blank optional values")
        self.assertEqual(blank_todo.course_name, "")
        self.assertIsNone(blank_todo.due_date)
        response = self.client.get(reverse("planner:dashboard"))
        self.assertContains(response, "Review chapter")
        self.assertContains(response, "History")
        self.assertContains(response, "Blank optional values")

    def test_whitespace_title_rejected_on_create_and_preserves_values(self):
        response = self.client.post(reverse("planner:todo-create"), {
            "title": "   ",
            "course_name": "Physics",
            "due_date": "2026-12-11",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Todo.objects.exists())
        self.assertContains(response, "Enter a todo title.")
        self.assertContains(response, 'value="Physics"')
        self.assertContains(response, 'value="2026-12-11"')
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(response, "invalid.focus()")

    def test_edit_rejects_blank_title_preserves_values_and_completion(self):
        todo = Todo.objects.create(
            title="Original",
            course_name="Math",
            due_date="2026-12-12",
            completed=True,
        )
        response = self.client.post(reverse("planner:todo-edit", args=[todo.pk]), {
            "title": "\t ",
            "course_name": "Retained course",
            "due_date": "2026-12-13",
        })
        todo.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(todo.completed)
        self.assertEqual(todo.title, "Original")
        self.assertContains(response, "Enter a todo title.")
        self.assertContains(response, 'value="Retained course"')
        self.assertContains(response, 'value="2026-12-13"')
        self.assertContains(response, 'aria-invalid="true"')

    def test_edit_persists_details_without_changing_completion(self):
        todo = Todo.objects.create(title="Old title", course_name="Old course", completed=True)
        response = self.client.post(reverse("planner:todo-edit", args=[todo.pk]), {
            "title": "New title",
            "course_name": "New course",
            "due_date": "2026-12-14",
        })
        self.assertEqual(response.status_code, 302)
        todo.refresh_from_db()
        self.assertEqual(todo.title, "New title")
        self.assertEqual(todo.course_name, "New course")
        self.assertEqual(str(todo.due_date), "2026-12-14")
        self.assertTrue(todo.completed)

    def test_completion_toggle_changes_both_directions_without_details(self):
        todo = Todo.objects.create(
            title="Keep me",
            course_name="Science",
            due_date="2026-12-15",
            completed=False,
        )
        response = self.client.post(reverse("planner:todo-toggle", args=[todo.pk]))
        self.assertEqual(response.status_code, 302)
        todo.refresh_from_db()
        self.assertTrue(todo.completed)
        self.assertEqual(todo.title, "Keep me")
        self.assertEqual(todo.course_name, "Science")
        self.assertEqual(str(todo.due_date), "2026-12-15")

        response = self.client.post(reverse("planner:todo-toggle", args=[todo.pk]))
        todo.refresh_from_db()
        self.assertFalse(todo.completed)
        self.assertEqual(todo.title, "Keep me")
        self.assertEqual(todo.course_name, "Science")


class TaskPageTests(TestCase):
    def test_priority_filter_and_search(self):
        today = timezone.localdate()
        Todo.objects.create(title="Urgent review", course_name="Biology", due_date=today, priority=Todo.Priority.HIGH)
        Todo.objects.create(title="Soon review", course_name="History", due_date=today + timedelta(days=3), priority=Todo.Priority.MEDIUM)
        Todo.objects.create(title="Later review", course_name="Math", due_date=today + timedelta(days=12), priority=Todo.Priority.LOW)

        response = self.client.get(reverse("planner:tasks"), {"priority": "high", "q": "urgent"})
        self.assertContains(response, "Urgent review")
        self.assertNotContains(response, "Soon review")
        self.assertNotContains(response, "Later review")
        self.assertContains(response, 'data-current="tasks"')

    def test_status_filter_combines_with_search_and_priority(self):
        Todo.objects.create(title="Open biology review", course_name="Biology", priority=Todo.Priority.HIGH)
        Todo.objects.create(title="Finished biology review", course_name="Biology", priority=Todo.Priority.HIGH, completed=True)
        Todo.objects.create(title="Open math review", course_name="Math", priority=Todo.Priority.HIGH)

        open_response = self.client.get(reverse("planner:tasks"), {
            "q": "Biology", "priority": "high", "status": "open",
        })
        self.assertContains(open_response, "Open biology review")
        self.assertNotContains(open_response, "Finished biology review")
        self.assertNotContains(open_response, "Open math review")
        self.assertEqual(open_response.context["filtered_task_count"], 1)

        completed_response = self.client.get(reverse("planner:tasks"), {
            "q": "Biology", "priority": "high", "status": "completed",
        })
        self.assertContains(completed_response, "Finished biology review")
        self.assertNotContains(completed_response, "Open biology review")
        self.assertEqual(completed_response.context["filtered_task_count"], 1)

    def test_due_state_labels_and_saved_priorities_are_rendered(self):
        today = timezone.localdate()
        Todo.objects.create(title="Past task", due_date=today - timedelta(days=1), priority=Todo.Priority.HIGH)
        Todo.objects.create(title="Today's task", due_date=today, priority=Todo.Priority.MEDIUM)
        Todo.objects.create(title="Future task", due_date=today + timedelta(days=2), priority=Todo.Priority.LOW)
        Todo.objects.create(title="Undated task", priority=Todo.Priority.LOW)
        Todo.objects.create(title="Finished past task", due_date=today - timedelta(days=2), completed=True)

        response = self.client.get(reverse("planner:tasks"))
        self.assertContains(response, "Overdue")
        self.assertContains(response, "Due today")
        self.assertContains(response, "Upcoming")
        self.assertContains(response, "No date")
        self.assertContains(response, "Completed")
        self.assertContains(response, "High priority")
        self.assertContains(response, "Medium priority")
        self.assertContains(response, "Low priority")
        self.assertEqual(response.context["overdue_task_count"], 1)

    def test_task_summary_counts_include_overdue_pending_only(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        Todo.objects.create(title="Overdue", due_date=yesterday)
        Todo.objects.create(title="Pending", due_date=timezone.localdate())
        Todo.objects.create(title="Done overdue", due_date=yesterday, completed=True)

        response = self.client.get(reverse("planner:tasks"))
        self.assertEqual(response.context["task_count"], 3)
        self.assertEqual(response.context["pending_task_count"], 2)
        self.assertEqual(response.context["completed_task_count"], 1)
        self.assertEqual(response.context["overdue_task_count"], 1)

    def test_task_creation_from_tasks_page_uses_existing_todo_model(self):
        response = self.client.post(reverse("planner:todo-create"), {
            "title": "Review chapter",
            "course_name": "History",
            "due_date": "2026-12-20",
            "return_to": "tasks",
        })
        self.assertRedirects(response, reverse("planner:tasks"))
        todo = Todo.objects.get()
        self.assertEqual(todo.title, "Review chapter")
        self.assertEqual(todo.course_name, "History")

    def test_task_edit_and_completion_reopen_from_tasks_page(self):
        todo = Todo.objects.create(title="Old title", course_name="Old course")
        response = self.client.post(reverse("planner:todo-edit", args=[todo.pk]), {
            "title": "New title", "course_name": "New course", "due_date": "", "return_to": "tasks",
        })
        self.assertRedirects(response, reverse("planner:tasks"))
        todo.refresh_from_db()
        self.assertEqual(todo.title, "New title")
        self.assertEqual(todo.course_name, "New course")

        response = self.client.post(reverse("planner:todo-toggle", args=[todo.pk]), {"return_to": "tasks"})
        self.assertRedirects(response, reverse("planner:tasks"))
        todo.refresh_from_db()
        self.assertTrue(todo.completed)

        self.client.post(reverse("planner:todo-toggle", args=[todo.pk]), {"return_to": "tasks"})
        todo.refresh_from_db()
        self.assertFalse(todo.completed)

    def test_new_task_defaults_to_medium_and_due_date_does_not_change_priority(self):
        todo = Todo.objects.create(title="Steady task", priority=Todo.Priority.HIGH)
        form = TodoForm({
            "title": "Steady task",
            "course_name": "",
            "due_date": (timezone.localdate() - timedelta(days=2)).isoformat(),
        }, instance=todo)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        todo.refresh_from_db()
        self.assertEqual(todo.priority, Todo.Priority.HIGH)
        self.assertLess(todo.due_date, timezone.localdate())

    def test_todo_form_defaults_new_tasks_to_medium(self):
        form = TodoForm({"title": "New form task", "course_name": "", "due_date": ""})
        self.assertTrue(form.is_valid(), form.errors)
        todo = form.save()
        self.assertEqual(todo.priority, Todo.Priority.MEDIUM)

    def test_task_priority_can_be_edited_and_is_rendered(self):
        todo = Todo.objects.create(title="Revise topic")
        response = self.client.post(reverse("planner:todo-edit", args=[todo.pk]), {
            "title": todo.title,
            "course_name": "",
            "due_date": "",
            "priority": Todo.Priority.HIGH,
            "return_to": "tasks",
        })
        self.assertRedirects(response, reverse("planner:tasks"))
        todo.refresh_from_db()
        self.assertEqual(todo.priority, Todo.Priority.HIGH)
        self.assertContains(self.client.get(reverse("planner:tasks")), "High priority")


class TodoPriorityMigrationTests(TransactionTestCase):
    migrate_from = ("planner", "0002_todo")
    migrate_to = ("planner", "0003_todo_priority")

    def tearDown(self):
        MigrationExecutor(connection).migrate(MigrationExecutor(connection).loader.graph.leaf_nodes())
        super().tearDown()

    def test_existing_todos_are_backfilled_without_changing_other_fields(self):
        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_from])
        old_apps = executor.loader.project_state([self.migrate_from]).apps
        OldTodo = old_apps.get_model("planner", "Todo")
        due_date = timezone.localdate() + timedelta(days=8)
        pending = OldTodo.objects.create(title="Pending old", course_name="Biology", due_date=due_date)
        completed = OldTodo.objects.create(
            title="Completed old", course_name="History", due_date=due_date,
            completed=True,
        )

        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_to])
        NewTodo = executor.loader.project_state([self.migrate_to]).apps.get_model("planner", "Todo")
        migrated_pending = NewTodo.objects.get(pk=pending.pk)
        migrated_completed = NewTodo.objects.get(pk=completed.pk)

        self.assertEqual(migrated_pending.priority, "medium")
        self.assertEqual(migrated_completed.priority, "medium")
        self.assertEqual((migrated_pending.title, migrated_pending.course_name, migrated_pending.due_date, migrated_pending.completed),
                         ("Pending old", "Biology", due_date, False))
        self.assertEqual((migrated_completed.title, migrated_completed.course_name, migrated_completed.due_date, migrated_completed.completed),
                         ("Completed old", "History", due_date, True))


class PlannerPageTests(TestCase):
    fixed_today = date(2025, 5, 15)

    def planner_get(self, params=None):
        with patch("planner.views.timezone.localdate", return_value=self.fixed_today):
            return self.client.get(reverse("planner:planner"), params or {})

    def test_month_navigation_and_active_navigation(self):
        response = self.planner_get({"month": "2025-04", "selected": "2025-04-12"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "April 2025")
        self.assertEqual(response.context["previous_month"], "2025-03")
        self.assertEqual(response.context["next_month"], "2025-05")
        self.assertContains(response, 'data-current="planner"')
        self.assertContains(response, 'href="/planner/" aria-current="page"')

    def test_calendar_weekday_alignment_and_number_of_days(self):
        response = self.planner_get({"month": "2024-02"})
        weeks = response.context["weeks"]
        self.assertEqual(weeks[0][0]["date"], date(2024, 1, 29))
        self.assertEqual(weeks[0][3]["date"], date(2024, 2, 1))
        days = [cell["date"] for week in weeks for cell in week if cell["is_current_month"]]
        self.assertEqual(len(days), calendar.monthrange(2024, 2)[1])

    def test_today_is_highlighted_using_local_date(self):
        response = self.planner_get({"month": "2025-05"})
        today_cells = [cell for week in response.context["weeks"] for cell in week if cell["is_today"]]
        self.assertEqual(len(today_cells), 1)
        self.assertEqual(today_cells[0]["date"], self.fixed_today)
        self.assertContains(response, 'class="planner-day-link"')
        self.assertContains(response, 'aria-current="date"')

    def test_multiple_todos_and_saved_priorities_show_on_their_due_date(self):
        first = Todo.objects.create(title="Lab preparation", course_name="Biology", due_date=date(2025, 5, 20), priority=Todo.Priority.HIGH)
        second = Todo.objects.create(title="Read chapter", course_name="History", due_date=date(2025, 5, 20), priority=Todo.Priority.LOW)
        response = self.planner_get({"month": "2025-05", "selected": "2025-05-20"})
        cell = next(cell for week in response.context["weeks"] for cell in week if cell["date"] == date(2025, 5, 20))
        self.assertEqual({todo.pk for todo in cell["todos"]}, {first.pk, second.pk})
        self.assertEqual({todo.priority for todo in cell["todos"]}, {Todo.Priority.HIGH, Todo.Priority.LOW})
        self.assertContains(response, "Lab preparation")
        self.assertContains(response, "Read chapter")
        self.assertContains(response, "High priority")
        self.assertContains(response, "Low priority")

    def test_overdue_today_upcoming_undated_and_completed_groups(self):
        overdue = Todo.objects.create(title="Past deadline", due_date=date(2025, 5, 10))
        Todo.objects.create(title="Completed past deadline", due_date=date(2025, 5, 11), completed=True)
        due_today = Todo.objects.create(title="Due now", due_date=self.fixed_today)
        completed_today = Todo.objects.create(title="Finished today", due_date=self.fixed_today, completed=True)
        upcoming = Todo.objects.create(title="Next week", due_date=date(2025, 5, 22))
        Todo.objects.create(title="Completed upcoming", due_date=date(2025, 5, 24), completed=True)
        undated = Todo.objects.create(title="No date")
        response = self.planner_get({"month": "2025-05", "selected": "2025-05-15"})

        self.assertEqual([todo.pk for todo in response.context["overdue_todos"]], [overdue.pk])
        self.assertEqual([todo.pk for todo in response.context["today_todos"]], [due_today.pk])
        self.assertEqual([todo.pk for todo in response.context["upcoming_todos"]], [upcoming.pk])
        self.assertEqual([todo.pk for todo in response.context["undated_todos"]], [undated.pk])
        self.assertContains(response, "Finished today")
        self.assertContains(response, "Completed")
        self.assertContains(response, "No date")

    def test_selected_date_details_follow_calendar_selection(self):
        Todo.objects.create(title="Selected task", due_date=date(2025, 5, 23), priority=Todo.Priority.MEDIUM)
        Todo.objects.create(title="Other day task", due_date=date(2025, 5, 24))
        response = self.planner_get({"month": "2025-05", "selected": "2025-05-23"})
        self.assertEqual(response.context["selected_date"], date(2025, 5, 23))
        self.assertEqual([todo.title for todo in response.context["selected_todos"]], ["Selected task"])
        self.assertContains(response, "Selected task")
