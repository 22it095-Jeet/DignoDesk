from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from appointments.models import Appointment


class Invoice(models.Model):
    class Status(models.TextChoices):
        PENDING = "Pending", "Pending"
        PAID = "Paid", "Paid"
        FAILED = "Failed", "Failed"

    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name="invoice")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Invoice #{self.id} for Appt {self.appointment_id}"


@receiver(post_save, sender=Appointment)
def create_invoice_and_sample(sender, instance: Appointment, created, **kwargs):
    if created:
        # Create Invoice (ensure amount from current tests)
        Invoice.objects.update_or_create(
            appointment=instance,
            defaults={"amount": instance.total_amount},
        )
        # Create Sample placeholder
        from lab_work.models import Sample
        Sample.objects.get_or_create(appointment=instance)
    else:
        # Keep invoice amount in sync if appointment total changes later
        try:
            inv = instance.invoice
            if inv.amount != instance.total_amount:
                inv.amount = instance.total_amount
                inv.save(update_fields=["amount"])
        except Invoice.DoesNotExist:
            pass


