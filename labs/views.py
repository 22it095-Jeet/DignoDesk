from datetime import date
from django.db.models import Sum, Count
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

from .models import Laboratory
from .serializers import LaboratorySerializer
from appointments.models import Appointment
from billing.models import Invoice
from lab_work.models import Sample


class PublicLabListView(generics.ListAPIView):
    queryset = Laboratory.objects.filter(is_verified=True)
    serializer_class = LaboratorySerializer
    permission_classes = [permissions.AllowAny]


class IsLabOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj: Laboratory):
        return request.user.is_authenticated and getattr(obj, "owner_id", None) == request.user.id

    def has_permission(self, request, view):
        return request.user.is_authenticated


class MyLabDashboardAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = LaboratorySerializer
    permission_classes = [IsLabOwner]

    def get_object(self):
        try:
            lab = Laboratory.objects.get(owner=self.request.user)
        except Laboratory.DoesNotExist:  # pragma: no cover - defensive
            raise PermissionDenied("No laboratory profile found for this user.")
        self.check_object_permissions(self.request, lab)
        return lab


class LabAnalyticsAPIView(generics.GenericAPIView):
    permission_classes = [IsLabOwner]

    def get(self, request):
        lab = Laboratory.objects.get(owner=request.user)
        today = date.today()
        today_revenue = (
            Invoice.objects.filter(
                appointment__lab=lab,
                issued_at__date=today,
                status=Invoice.Status.PAID,
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )
        total_pending_samples = Sample.objects.filter(
            appointment__lab=lab,
            status__in=[Sample.Status.PENDING_COLLECTION, Sample.Status.COLLECTED, Sample.Status.PROCESSING],
        ).count()
        monthly_appointments_count = (
            Appointment.objects.filter(
                lab=lab,
                appointment_datetime__year=today.year,
                appointment_datetime__month=today.month,
            ).aggregate(count=Count("id"))["count"]
            or 0
        )
        return Response(
            {
                "today_revenue": today_revenue,
                "total_pending_samples": total_pending_samples,
                "monthly_appointments_count": monthly_appointments_count,
            }
        )


from django.shortcuts import render

def search_labs(request):
    city = request.GET.get("city", "").strip()
    labs = []
    if city:
        labs = Laboratory.objects.filter(is_verified=True, city__icontains=city)
    return render(request, "labs/search_results.html", {"labs": labs, "city": city})

