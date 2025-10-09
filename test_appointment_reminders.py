import os
import datetime
import json
from unittest.mock import patch

# Ensure Django settings are configured when running this file directly
try:
    from django.conf import settings  # type: ignore
    if not settings.configured:
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "diagnodesk.settings")
        import django  # type: ignore
        django.setup()
except Exception:
    # If import fails under the test runner, it will already be configured; ignore
    pass

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from django.core import mail

from labs.models import Laboratory
from appointments.models import Appointment
from appointments.tasks import send_appointment_reminder


class AppointmentReminderTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.User = get_user_model()

    def _create_lab(self, owner_username: str = "owner") -> Laboratory:
        owner = self.User.objects.create_user(username=owner_username, password="x")
        license_file = SimpleUploadedFile(
            "dummy.pdf", b"%PDF-1.4 test file", content_type="application/pdf"
        )
        lab = Laboratory.objects.create(
            name="Lab A",
            owner=owner,
            address="addr",
            phone_number="1234567890",
            license_document=license_file,
        )
        return lab

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_schedules_reminder_24h_before(self):
        patient = self.User.objects.create_user(
            username="p1", password="x", email="p1@example.com"
        )
        lab = self._create_lab()

        appt_time = timezone.now() + datetime.timedelta(hours=26)

        self.client.force_login(patient)
        url = reverse("appointments:book")
        payload = {
            "lab": lab.id,
            "appointment_datetime": appt_time.isoformat(),
            "test_ids": [],
        }

        applied: dict = {}

        def fake_apply_async(args=None, eta=None, **kwargs):
            applied["args"] = args
            applied["eta"] = eta

        with patch(
            "appointments.views.send_appointment_reminder.apply_async",
            side_effect=fake_apply_async,
        ):
            resp = self.client.post(
                url, data=json.dumps(payload), content_type="application/json"
            )

        self.assertIn(resp.status_code, (200, 201))
        self.assertIn("args", applied)
        self.assertIn("eta", applied)
        latest_id = Appointment.objects.latest("id").id
        self.assertEqual(applied["args"], [latest_id])
        expected_eta = appt_time - datetime.timedelta(hours=24)
        self.assertLess(abs((applied["eta"] - expected_eta).total_seconds()), 1)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_send_appointment_reminder_sends_email(self):
        patient = self.User.objects.create_user(
            username="p2", password="x", email="p2@example.com"
        )
        lab = self._create_lab(owner_username="owner2")
        appt_time = timezone.now() + datetime.timedelta(days=1)
        appt = Appointment.objects.create(
            patient=patient, lab=lab, appointment_datetime=appt_time
        )

        # Execute the task which should send an email using locmem backend
        send_appointment_reminder(appt.id)

        # Inspect the outbox for sent emails
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertIn("Appointment Reminder", message.subject)
        self.assertIn(patient.email, message.to)
        self.assertIn(lab.name, message.body)
        self.assertIn(str(appt.appointment_datetime.date()), message.body)
