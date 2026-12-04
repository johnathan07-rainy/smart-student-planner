import json
from datetime import date
from unittest.mock import patch

import httpx
from groq import APIConnectionError, APIStatusError
from django.test import TestCase, override_settings
from django.urls import reverse

from .ai_tasks import (
    AiTaskApiError,
    AiTaskConfigurationError,
    AiTaskResponseError,
    extract_task_details,
    summarize_note,
)
from .models import Note, Todo


VALID_DETAILS = {
    "title": "Revise chapter 4",
    "course_name": "Embedded Systems",
    "due_date": "2026-12-10",
    "priority": "high",
}


class MockGroqCompletion:
    def __init__(self, content):
        self.choices = [type("Choice", (), {
            "message": type("Message", (), {"content": content})(),
        })()]


def groq_response(details):
    content = details if isinstance(details, str) else json.dumps(details)
    return MockGroqCompletion(content)


def mock_groq_client(test_case, completion=None, error=None):
    groq_patch = patch("planner.ai_tasks.Groq")
    mocked_groq = groq_patch.start()
    test_case.addCleanup(groq_patch.stop)
    create = mocked_groq.return_value.chat.completions.create
    if error:
        create.side_effect = error
    else:
        create.return_value = completion
    return create


class GroqTaskExtractionTests(TestCase):
    def test_valid_groq_response_extracts_task_fields(self):
        mocked_create = mock_groq_client(self, completion=groq_response(VALID_DETAILS))
        result = extract_task_details(
            "Embedded Systems exam on December 10; revise chapter 4; high priority.",
            api_key="test-key",
            model="test-llama-model",
            today=date(2026, 12, 1),
        )

        self.assertEqual(result, VALID_DETAILS)
        self.assertEqual(mocked_create.call_args.kwargs["model"], "test-llama-model")
        self.assertEqual(mocked_create.call_args.kwargs["response_format"], {"type": "json_object"})
        self.assertEqual(mocked_create.call_args.kwargs["messages"][0]["role"], "system")

    def test_invalid_json_is_rejected(self):
        mock_groq_client(self, completion=groq_response("not json"))
        with self.assertRaises(AiTaskResponseError):
            extract_task_details("Revise chapter 4", api_key="test-key", model="test-model")

    def test_invalid_priority_is_rejected(self):
        details = {**VALID_DETAILS, "priority": "urgent"}
        mock_groq_client(self, completion=groq_response(details))
        with self.assertRaises(AiTaskResponseError):
            extract_task_details("Revise chapter 4", api_key="test-key", model="test-model")

    def test_invalid_calendar_date_is_rejected(self):
        details = {**VALID_DETAILS, "due_date": "2026-02-30"}
        mock_groq_client(self, completion=groq_response(details))
        with self.assertRaises(AiTaskResponseError):
            extract_task_details("Revise chapter 4", api_key="test-key", model="test-model")

    def test_groq_api_failure_is_reported_without_leaking_provider_details(self):
        request = httpx.Request("POST", "https://api.groq.com")
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            mocked_groq.return_value.chat.completions.create.side_effect = APIConnectionError(request=request)
            with self.assertLogs("planner.ai_tasks", level="ERROR") as captured:
                with self.assertRaises(AiTaskApiError) as error:
                    extract_task_details("Revise chapter 4", api_key="test-key", model="test-model")
        self.assertIn("APIConnectionError", " ".join(captured.output))
        self.assertNotIn("test-key", " ".join(captured.output))
        self.assertNotIn("provider internals", str(error.exception))

    def test_http_failure_logs_status_and_provider_error_without_api_key(self):
        request = httpx.Request("POST", "https://api.groq.com")
        response = httpx.Response(403, request=request)
        provider_error = APIStatusError(
            "Cloudflare rejected request", response=response,
            body={"error": {"message": "error code: 1010", "key": "secret-test-key"}},
        )
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            mocked_groq.return_value.chat.completions.create.side_effect = provider_error
            with self.assertLogs("planner.ai_tasks", level="ERROR") as captured:
                with self.assertRaises(AiTaskApiError):
                    extract_task_details("Revise chapter 4", api_key="secret-test-key", model="test-model")
        log_output = " ".join(captured.output)
        self.assertIn("HTTP 403", log_output)
        self.assertIn("error code: 1010", log_output)
        self.assertNotIn("secret-test-key", log_output)

    def test_network_failure_is_reported_as_friendly_api_error(self):
        request = httpx.Request("POST", "https://api.groq.com")
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            mocked_groq.return_value.chat.completions.create.side_effect = APIConnectionError(request=request)
            with self.assertRaises(AiTaskApiError):
                extract_task_details("Revise chapter 4", api_key="test-key", model="test-model")

    def test_missing_api_key_is_reported_without_a_network_request(self):
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            with self.assertRaises(AiTaskConfigurationError):
                extract_task_details("Revise chapter 4", api_key="", model="test-model")
        mocked_groq.assert_not_called()


class AiTaskWorkflowTests(TestCase):
    @override_settings(GROQ_API_KEY="test-key", GROQ_MODEL="test-llama-model")
    def test_ai_preview_does_not_save_a_task(self):
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            mocked_groq.return_value.chat.completions.create.return_value = groq_response(VALID_DETAILS)
            response = self.client.post(reverse("planner:ai-task-preview"), {
                "description": "Embedded Systems exam on December 10; revise chapter 4; high priority.",
            })

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "planner/tasks.html")
        self.assertContains(response, "Task preview")
        self.assertContains(response, "Not saved")
        self.assertContains(response, "Confirm and save task")
        self.assertEqual(response.context["ai_preview_form"].prefix, "ai-preview")
        self.assertFalse(Todo.objects.exists())

    @override_settings(GROQ_API_KEY="test-key", GROQ_MODEL="test-llama-model")
    def test_confirmation_saves_exactly_one_task_and_preview_cannot_be_replayed(self):
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            mocked_groq.return_value.chat.completions.create.return_value = groq_response(VALID_DETAILS)
            preview_response = self.client.post(reverse("planner:ai-task-preview"), {
                "description": "Embedded Systems exam on December 10; revise chapter 4; high priority.",
            })

        self.assertFalse(Todo.objects.exists())
        post_data = {
            "draft_id": preview_response.context["ai_draft_id"],
            "description": "Embedded Systems exam on December 10; revise chapter 4; high priority.",
            "ai-preview-title": "Review chapter 4",
            "ai-preview-course_name": "Embedded Systems",
            "ai-preview-due_date": "2026-12-11",
            "ai-preview-priority": "high",
        }
        response = self.client.post(reverse("planner:ai-task-confirm"), post_data)
        self.assertRedirects(response, reverse("planner:tasks"))
        self.assertEqual(Todo.objects.count(), 1)

        todo = Todo.objects.get()
        self.assertEqual(todo.title, "Review chapter 4")
        self.assertEqual(todo.course_name, "Embedded Systems")
        self.assertEqual(todo.due_date, date(2026, 12, 11))
        self.assertEqual(todo.priority, Todo.Priority.HIGH)

        replay_response = self.client.post(reverse("planner:ai-task-confirm"), post_data)
        self.assertEqual(replay_response.status_code, 200)
        self.assertContains(replay_response, "preview expired")
        self.assertEqual(Todo.objects.count(), 1)

    @override_settings(GROQ_API_KEY="", GROQ_MODEL="test-llama-model")
    def test_missing_api_key_shows_clear_message_and_saves_nothing(self):
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            response = self.client.post(reverse("planner:ai-task-preview"), {
                "description": "Revise chapter 4 tomorrow.",
            })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Set GROQ_API_KEY")
        mocked_groq.assert_not_called()
        self.assertFalse(Todo.objects.exists())

    @override_settings(GROQ_API_KEY="test-key", GROQ_MODEL="test-llama-model")
    def test_provider_failure_shows_friendly_message_and_saves_nothing(self):
        request = httpx.Request("POST", "https://api.groq.com")
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            mocked_groq.return_value.chat.completions.create.side_effect = APIConnectionError(request=request)
            with self.assertLogs("planner.ai_tasks", level="ERROR"):
                response = self.client.post(reverse("planner:ai-task-preview"), {
                    "description": "Revise chapter 4 tomorrow.",
                })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Groq could not create a task preview")
        self.assertFalse(Todo.objects.exists())

    @override_settings(GROQ_API_KEY="test-key", GROQ_MODEL="test-llama-model")
    def test_manual_task_creation_still_uses_existing_view_and_form(self):
        response = self.client.post(reverse("planner:todo-create"), {
            "title": "Manually entered task",
            "course_name": "Math",
            "due_date": "2026-12-20",
            "priority": "medium",
            "return_to": "tasks",
        })
        self.assertRedirects(response, reverse("planner:tasks"))
        self.assertEqual(Todo.objects.count(), 1)
        self.assertEqual(Todo.objects.get().title, "Manually entered task")

VALID_NOTE_SUMMARY = {
    "summary": "Mitochondria produce most cellular ATP through cellular respiration.",
    "key_concepts": ["Mitochondria", "ATP", "Cellular respiration"],
    "revision_points": ["Explain how respiration produces ATP."],
}


class AiNoteSummarizationTests(TestCase):
    @override_settings(GROQ_API_KEY="test-key", GROQ_MODEL="openai/gpt-oss-120b")
    def test_summary_is_displayed_and_original_note_is_preserved(self):
        note = Note.objects.create(
            title="Cellular energy", body="Mitochondria produce ATP through respiration.", course_name="Biology",
        )
        mocked_create = mock_groq_client(self, completion=groq_response(VALID_NOTE_SUMMARY))

        response = self.client.post(reverse("planner:note-summarise", args=[note.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "AI study summary")
        self.assertContains(response, "Mitochondria")
        self.assertContains(response, "Revision points")
        self.assertEqual(mocked_create.call_args.kwargs["model"], "openai/gpt-oss-120b")
        prompt = " ".join(message["content"] for message in mocked_create.call_args.kwargs["messages"])
        self.assertIn(note.title, prompt)
        self.assertIn(note.body, prompt)
        note.refresh_from_db()
        self.assertEqual((note.title, note.body, note.course_name), (
            "Cellular energy", "Mitochondria produce ATP through respiration.", "Biology",
        ))

    @override_settings(GROQ_API_KEY="test-key", GROQ_MODEL="openai/gpt-oss-120b")
    def test_invalid_summary_response_shows_error_without_modifying_note(self):
        note = Note.objects.create(title="Lecture", body="Original text")
        mock_groq_client(self, completion=groq_response("not JSON"))
        response = self.client.post(reverse("planner:note-summarise", args=[note.pk]))
        self.assertContains(response, "Groq returned an invalid summary")
        note.refresh_from_db()
        self.assertEqual(note.body, "Original text")

    @override_settings(GROQ_API_KEY="test-key", GROQ_MODEL="openai/gpt-oss-120b")
    def test_api_failure_shows_friendly_error_and_preserves_note(self):
        note = Note.objects.create(title="Lecture", body="Original text")
        request = httpx.Request("POST", "https://api.groq.com")
        response_error = APIStatusError(
            "provider error", response=httpx.Response(403, request=request),
            body={"error": {"message": "denied"}},
        )
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            mocked_groq.return_value.chat.completions.create.side_effect = response_error
            with self.assertLogs("planner.ai_tasks", level="ERROR"):
                result = self.client.post(reverse("planner:note-summarise", args=[note.pk]))
        self.assertContains(result, "Groq could not summarise this note")
        note.refresh_from_db()
        self.assertEqual(note.body, "Original text")

    @override_settings(GROQ_API_KEY="test-key", GROQ_MODEL="openai/gpt-oss-120b")
    def test_empty_note_and_missing_key_fail_gracefully_without_api_call(self):
        note = Note.objects.create(title="Empty", body="   ")
        with patch("planner.ai_tasks.Groq") as mocked_groq:
            response = self.client.post(reverse("planner:note-summarise", args=[note.pk]))
        self.assertContains(response, "This note is empty")
        mocked_groq.assert_not_called()

        note.body = "A useful note."
        note.save(update_fields=["body"])
        with override_settings(GROQ_API_KEY=""):
            with patch("planner.ai_tasks.Groq") as mocked_groq:
                response = self.client.post(reverse("planner:note-summarise", args=[note.pk]))
        self.assertContains(response, "Set GROQ_API_KEY")
        mocked_groq.assert_not_called()
