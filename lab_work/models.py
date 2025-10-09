import uuid
from django.db import models
from appointments.models import Appointment


class Sample(models.Model):
    class Status(models.TextChoices):
        PENDING_COLLECTION = "Pending Collection", "Pending Collection"
        COLLECTED = "Collected", "Collected"
        PROCESSING = "Processing", "Processing"
        COMPLETED = "Completed", "Completed"

    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name="sample")
    sample_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.PENDING_COLLECTION)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Sample {self.sample_id}"


class Report(models.Model):
    sample = models.OneToOneField(Sample, on_delete=models.CASCADE, related_name="report")
    report_id = models.CharField(max_length=50, unique=True)
    generated_at = models.DateTimeField()
    summary = models.TextField(blank=True, null=True, help_text="AI-generated summary of the report.")

    def __str__(self) -> str:
        return f"Report {self.report_id}"


class ReportResult(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="results")
    parameter_name = models.CharField(max_length=100)
    value = models.CharField(max_length=100)
    unit = models.CharField(max_length=50)
    reference_range = models.CharField(max_length=100)
    is_abnormal = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        # Placeholder logic: cannot parse arbitrary ranges reliably; leave as provided or extend later
        self.is_abnormal = bool(self.is_abnormal)
        super().save(*args, **kwargs)


