from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from celery import shared_task

from .models import Appointment


@shared_task
def send_appointment_reminder(appointment_id: int):
    try:
        appt = Appointment.objects.select_related("patient", "lab").get(id=appointment_id)
    except Appointment.DoesNotExist:
        return
    subject = f"Appointment Reminder - {appt.lab.name}"
    message = (
        f"Dear {getattr(appt.patient, 'first_name', appt.patient.username)},\n\n"
        f"This is a reminder for your appointment at {appt.lab.name} on {appt.appointment_datetime}.\n\n"
        f"Thank you."
    )
    recipient_list = [appt.patient.email] if appt.patient.email else []
    if recipient_list:
        send_mail(subject, message, getattr(settings, "DEFAULT_FROM_EMAIL", None), recipient_list)
