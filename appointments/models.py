from django.db import models
from django.conf import settings
from labs.models import Laboratory
from tests.models import LabTest


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "Pending", "Pending"
        APPROVED = "Approved", "Approved"
        COMPLETED = "Completed", "Completed"
        CANCELED = "Canceled", "Canceled"
        REJECTED = "Rejected", "Rejected"

    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointments")
    lab = models.ForeignKey(Laboratory, on_delete=models.CASCADE, related_name="appointments")
    tests = models.ManyToManyField(LabTest, related_name="appointments")
    appointment_datetime = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    rejection_reason = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-appointment_datetime"]

    def __str__(self) -> str:
        return f"Appt {self.id} - {self.patient} at {self.lab}"


class HomeCollection(models.Model):
    class Status(models.TextChoices):
        REQUESTED = "Requested", "Requested"
        SCHEDULED = "Scheduled", "Scheduled"
        COMPLETED = "Completed", "Completed"
        CANCELLED = "Cancelled", "Cancelled"
        REJECTED = "Rejected", "Rejected"

    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="home_collections")
    lab = models.ForeignKey(Laboratory, on_delete=models.CASCADE, related_name="home_collections")
    tests = models.ManyToManyField(LabTest, related_name="home_collections")
    
    # Patient address fields for home collection
    address_line = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=6)
    
    preferred_datetime = models.DateTimeField()
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.REQUESTED)
    phlebotomist = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Home Collection {self.id} - {self.patient} at {self.lab}"


