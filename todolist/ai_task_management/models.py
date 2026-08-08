from django.db import models

# Create your models here.
from task.models import Task
from task.models import SubTask

# in models.py

class Microtask(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="microtasks")
    subtask = models.ForeignKey(SubTask, on_delete=models.CASCADE, related_name="microtasks", null=True, blank=True)
    title = models.CharField(max_length=255)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('subtask', 'title')


    def __str__(self):
        return self.title


class AIGenerationLog(models.Model):
    FEATURE_CHOICES = [
        ("subtasks", "Subtasks"),
        ("microtasks", "Microtasks"),
        ("study_plan", "Study Plan"),
    ]

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="ai_generation_logs")
    subtask = models.ForeignKey(SubTask, on_delete=models.SET_NULL, null=True, blank=True, related_name="ai_generation_logs")
    feature = models.CharField(max_length=30, choices=FEATURE_CHOICES)
    prompt_hash = models.CharField(max_length=64, blank=True, default="")
    latency_ms = models.PositiveIntegerField(default=0)
    used_cache = models.BooleanField(default=False)
    used_fallback = models.BooleanField(default=False)
    retries = models.PositiveSmallIntegerField(default=0)
    success = models.BooleanField(default=True)
    quality_score = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    explainability = models.JSONField(default=dict, blank=True)
    output_count = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)


class AIGenerationJob(models.Model):
    STATUS_CHOICES = [
        ("queued", "Queued"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="ai_jobs")
    feature = models.CharField(max_length=40, default="subtasks")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="queued")
    payload = models.JSONField(default=dict, blank=True)
    result = models.JSONField(default=dict, blank=True)
    error = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
