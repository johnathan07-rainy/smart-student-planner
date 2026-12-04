from django import forms

from .models import Note, Todo


class NoteForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["title"].error_messages["required"] = "Enter a note title."
        self.fields["body"].error_messages["required"] = "Enter the note body."
        if self.prefix and getattr(self.instance, "pk", None):
            self.fields["title"].widget.attrs["aria-describedby"] = f"note-edit-title-error-{self.instance.pk}"
            self.fields["body"].widget.attrs["aria-describedby"] = f"note-edit-body-error-{self.instance.pk}"
            self.fields["course_name"].widget.attrs["aria-describedby"] = f"note-edit-course-error-{self.instance.pk}"
        for name, field in self.fields.items():
            if name in self.errors:
                field.widget.attrs["aria-invalid"] = "true"

    class Meta:
        model = Note
        fields = ("title", "body", "course_name")
        labels = {
            "title": "Note title",
            "body": "Study note",
            "course_name": "Course label",
        }
        widgets = {
            "title": forms.TextInput(attrs={"aria-describedby": "title-error"}),
            "body": forms.Textarea(attrs={"rows": 5, "aria-describedby": "body-error"}),
            "course_name": forms.TextInput(attrs={"aria-describedby": "course-name-error"}),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Enter a note title.")
        return title

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        if not body:
            raise forms.ValidationError("Enter the note body.")
        return body


class TodoForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["priority"].required = False
        self.fields["title"].error_messages["required"] = "Enter a todo title."
        if self.prefix:
            suffix = self.prefix
        elif getattr(self.instance, "pk", None):
            suffix = f"edit-{self.instance.pk}"
        else:
            suffix = "create"
        if self.prefix:
            title_error_id = f"todo-{suffix}-title-error"
            course_error_id = f"todo-{suffix}-course-error"
            due_error_id = f"todo-{suffix}-due-date-error"
            priority_error_id = f"todo-{suffix}-priority-error"
        else:
            title_error_id = "todo-title-error" if suffix == "create" else f"todo-edit-title-error-{self.instance.pk}"
            course_error_id = "todo-course-error" if suffix == "create" else f"todo-edit-course-error-{self.instance.pk}"
            due_error_id = "todo-due-date-error" if suffix == "create" else f"todo-edit-due-date-error-{self.instance.pk}"
            priority_error_id = "todo-priority-error" if suffix == "create" else f"todo-edit-priority-error-{self.instance.pk}"
        self.fields["title"].widget.attrs["id"] = f"todo-{suffix}-title"
        self.fields["course_name"].widget.attrs["id"] = f"todo-{suffix}-course"
        self.fields["due_date"].widget.attrs["id"] = f"todo-{suffix}-due-date"
        self.fields["priority"].widget.attrs["id"] = f"todo-{suffix}-priority"
        self.fields["title"].widget.attrs["aria-describedby"] = title_error_id
        self.fields["course_name"].widget.attrs["aria-describedby"] = course_error_id
        self.fields["due_date"].widget.attrs["aria-describedby"] = due_error_id
        self.fields["priority"].widget.attrs["aria-describedby"] = priority_error_id
        for name, field in self.fields.items():
            if name in self.errors:
                field.widget.attrs["aria-invalid"] = "true"

    class Meta:
        model = Todo
        fields = ("title", "course_name", "due_date", "priority")
        labels = {
            "title": "Todo title",
            "course_name": "Course label",
            "due_date": "Due date",
            "priority": "Priority",
        }
        widgets = {
            "title": forms.TextInput(),
            "course_name": forms.TextInput(),
            "due_date": forms.DateInput(attrs={"type": "date"}),
            "priority": forms.Select(),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Enter a todo title.")
        return title

    def clean_course_name(self):
        return self.cleaned_data["course_name"].strip()

    def clean_priority(self):
        return self.cleaned_data.get("priority") or self.instance.priority or Todo.Priority.MEDIUM


class AiTaskDescriptionForm(forms.Form):
    description = forms.CharField(
        label="Describe your task",
        max_length=1200,
        strip=True,
        widget=forms.Textarea(attrs={
            "rows": 4,
            "placeholder": "For example: I have an Embedded Systems exam on December 10. I need to revise chapter 4. This is high priority.",
            "aria-describedby": "ai-task-description-help ai-task-description-error",
        }),
        error_messages={
            "required": "Describe the task you want to create.",
            "max_length": "Keep the description under 1,200 characters.",
        },
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "description" in self.errors:
            self.fields["description"].widget.attrs["aria-invalid"] = "true"

    def clean_description(self):
        return self.cleaned_data["description"].strip()
