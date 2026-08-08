from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("task", "0006_alter_task_options"),
        ("ai_task_management", "0003_alter_microtask_unique_together"),
    ]

    operations = [
        migrations.CreateModel(
            name="AIGenerationJob",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("feature", models.CharField(default="subtasks", max_length=40)),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("queued", "Queued"),
                            ("processing", "Processing"),
                            ("completed", "Completed"),
                            ("failed", "Failed"),
                        ],
                        default="queued",
                        max_length=20,
                    ),
                ),
                ("payload", models.JSONField(blank=True, default=dict)),
                ("result", models.JSONField(blank=True, default=dict)),
                ("error", models.TextField(blank=True, default="")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "task",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ai_jobs", to="task.task"),
                ),
            ],
            options={"ordering": ("-created_at",)},
        ),
        migrations.CreateModel(
            name="AIGenerationLog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "feature",
                    models.CharField(
                        choices=[
                            ("subtasks", "Subtasks"),
                            ("microtasks", "Microtasks"),
                            ("study_plan", "Study Plan"),
                        ],
                        max_length=30,
                    ),
                ),
                ("prompt_hash", models.CharField(blank=True, default="", max_length=64)),
                ("latency_ms", models.PositiveIntegerField(default=0)),
                ("used_cache", models.BooleanField(default=False)),
                ("used_fallback", models.BooleanField(default=False)),
                ("retries", models.PositiveSmallIntegerField(default=0)),
                ("success", models.BooleanField(default=True)),
                ("quality_score", models.DecimalField(decimal_places=2, default=0, max_digits=4)),
                ("explainability", models.JSONField(blank=True, default=dict)),
                ("output_count", models.PositiveSmallIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "subtask",
                    models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="ai_generation_logs", to="task.subtask"),
                ),
                (
                    "task",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ai_generation_logs", to="task.task"),
                ),
            ],
            options={"ordering": ("-created_at",)},
        ),
    ]
