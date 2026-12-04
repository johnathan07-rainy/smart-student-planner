from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("planner", "0002_todo"),
    ]

    operations = [
        migrations.AddField(
            model_name="todo",
            name="priority",
            field=models.CharField(
                choices=[("high", "High"), ("medium", "Medium"), ("low", "Low")],
                default="medium",
                max_length=6,
            ),
        ),
    ]
