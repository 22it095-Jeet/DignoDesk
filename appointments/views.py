from django.db import transaction
from rest_framework import generics, permissions
from rest_framework.response import Response
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from django.views.generic import TemplateView, FormView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.template.loader import render_to_string

from .models import Appointment, HomeCollection
from .serializers import AppointmentSerializer
from .forms import HomeCollectionBookingForm
from users.permissions import IsPatientUser, IsLabOwner
from .tasks import send_appointment_reminder


class BookAppointmentView(generics.CreateAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsPatientUser]

    @transaction.atomic
    def perform_create(self, serializer):
        appointment = serializer.save(patient=self.request.user)
        # Calculate total based on chosen tests
        total = 0
        for lab_test in appointment.tests.all():
            total += lab_test.price
        appointment.total_amount = total
        appointment.save(update_fields=["total_amount"])
        # Schedule reminder 24 hours before
        reminder_time = appointment.appointment_datetime - timezone.timedelta(hours=24)
        if reminder_time > timezone.now():
            send_appointment_reminder.apply_async(args=[appointment.id], eta=reminder_time)


class MyAppointmentsView(generics.ListAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsPatientUser]

    def get_queryset(self):
        return Appointment.objects.filter(patient=self.request.user).order_by("-appointment_datetime")


class LabAppointmentsView(generics.ListAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if IsLabOwner().has_permission(self.request, self):
            return Appointment.objects.filter(lab__owner=user)
        return Appointment.objects.none()


@login_required
@require_POST
def approve_appointment(request):
    from .models import Appointment
    appt_id = request.POST.get("appointment_id")
    if not appt_id:
        return redirect("users:lab-dashboard")
    try:
        appt = Appointment.objects.get(id=appt_id, lab__owner=request.user)
        appt.status = Appointment.Status.APPROVED
        appt.save(update_fields=["status"])
    except Appointment.DoesNotExist:
        pass
    return redirect("users:lab-dashboard")


class BookHomeCollectionView(LoginRequiredMixin, FormView):
    template_name = "appointments/book_home_collection.html"
    form_class = HomeCollectionBookingForm
    success_url = "users:patient-dashboard"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        with transaction.atomic():
            # Create the home collection request
            home_collection = form.save(commit=False)
            home_collection.patient = self.request.user
            home_collection.lab = form.cleaned_data['lab']
            home_collection.preferred_datetime = form.cleaned_data['preferred_datetime']
            home_collection.save()
            
            # Add selected tests
            home_collection.tests.set(form.cleaned_data['tests'])
            
            messages.success(
                self.request, 
                f"Home collection request submitted successfully! Your request ID is #{home_collection.id}. "
                f"The lab will contact you to confirm the schedule."
            )
        
        return redirect(self.success_url)
    
    def form_invalid(self, form):
        # Handle form validation errors, especially for tests field
        messages.error(self.request, "Please correct the errors below and try again.")
        return super().form_invalid(form)


def get_tests_for_lab(request, lab_id):
    """AJAX endpoint to get tests for a specific lab"""
    from tests.models import LabTest
    tests = LabTest.objects.filter(lab_id=lab_id, is_available=True).select_related("master_test")
    html = render_to_string("partials/test_checkboxes.html", {"lab_tests": tests})
    return HttpResponse(html)


class ManageHomeCollectionsView(LoginRequiredMixin, TemplateView):
    template_name = "appointments/manage_home_collections.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Only show home collections for the current lab owner
        lab = getattr(self.request.user, 'laboratory', None)
        if lab:
            home_collections = HomeCollection.objects.filter(lab=lab).select_related('patient').prefetch_related('tests')
            context.update({
                'home_collections': home_collections,
                'lab': lab
            })
        return context


@login_required
@require_POST
def schedule_home_collection(request):
    """Schedule a home collection request"""
    collection_id = request.POST.get("collection_id")
    phlebotomist = request.POST.get("phlebotomist", "").strip()
    
    if not collection_id:
        messages.error(request, "Invalid request.")
        return redirect("appointments:manage-home-collections")
    
    try:
        home_collection = HomeCollection.objects.get(
            id=collection_id, 
            lab__owner=request.user,
            status=HomeCollection.Status.REQUESTED
        )
        
        if phlebotomist:
            home_collection.phlebotomist = phlebotomist
        home_collection.status = HomeCollection.Status.SCHEDULED
        home_collection.save()
        
        messages.success(
            request, 
            f"Home collection #{home_collection.id} has been scheduled successfully!"
        )
    except HomeCollection.DoesNotExist:
        messages.error(request, "Home collection request not found or already processed.")
    
    return redirect("appointments:manage-home-collections")


@login_required
@require_POST
def reject_appointment(request):
    """Reject an appointment request"""
    appointment_id = request.POST.get("appointment_id")
    rejection_reason = request.POST.get("rejection_reason", "").strip()
    
    if not appointment_id or not rejection_reason:
        messages.error(request, "Invalid request. Please provide a rejection reason.")
        return redirect("users:lab-appointments-web")
    
    try:
        appointment = Appointment.objects.get(
            id=appointment_id, 
            lab__owner=request.user,
            status=Appointment.Status.PENDING
        )
        
        appointment.status = Appointment.Status.REJECTED
        appointment.rejection_reason = rejection_reason
        appointment.save()
        
        messages.success(
            request, 
            f"Appointment #{appointment.id} has been rejected successfully!"
        )
    except Appointment.DoesNotExist:
        messages.error(request, "Appointment not found or already processed.")
    
    return redirect("users:lab-appointments-web")


@login_required
@require_POST
def reject_home_collection(request):
    """Reject a home collection request"""
    collection_id = request.POST.get("collection_id")
    rejection_reason = request.POST.get("rejection_reason", "").strip()
    
    if not collection_id or not rejection_reason:
        messages.error(request, "Invalid request. Please provide a rejection reason.")
        return redirect("appointments:manage-home-collections")
    
    try:
        home_collection = HomeCollection.objects.get(
            id=collection_id, 
            lab__owner=request.user,
            status=HomeCollection.Status.REQUESTED
        )
        
        home_collection.status = HomeCollection.Status.REJECTED
        home_collection.rejection_reason = rejection_reason
        home_collection.save()
        
        messages.success(
            request, 
            f"Home collection #{home_collection.id} has been rejected successfully!"
        )
    except HomeCollection.DoesNotExist:
        messages.error(request, "Home collection request not found or already processed.")
    
    return redirect("appointments:manage-home-collections")


@login_required
@require_POST
def cancel_appointment_patient(request):
    """Cancel an appointment by patient"""
    appointment_id = request.POST.get("appointment_id")
    
    if not appointment_id:
        messages.error(request, "Invalid request.")
        return redirect("users:patient-appointments")
    
    try:
        appointment = Appointment.objects.get(
            id=appointment_id, 
            patient=request.user,
            status__in=[Appointment.Status.PENDING, Appointment.Status.APPROVED]
        )
        
        appointment.status = Appointment.Status.CANCELED
        appointment.save()
        
        messages.success(
            request, 
            f"Appointment #{appointment.id} has been cancelled successfully!"
        )
    except Appointment.DoesNotExist:
        messages.error(request, "Appointment not found or cannot be cancelled.")
    
    return redirect("users:patient-appointments")


