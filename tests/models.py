from django.db import models
from labs.models import Laboratory


class MasterTest(models.Model):
    name = models.CharField(max_length=255, unique=True)
    short_name = models.CharField(max_length=50, unique=True)
    category = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.short_name})"


class LabTest(models.Model):
    lab = models.ForeignKey(Laboratory, on_delete=models.CASCADE, related_name="lab_tests")
    master_test = models.ForeignKey(MasterTest, on_delete=models.CASCADE, related_name="lab_tests")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)

    class Meta:
        unique_together = ("lab", "master_test")
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.lab.name} - {self.master_test.short_name}"


