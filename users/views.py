from django.contrib.auth import get_user_model
from labs.models import Laboratory

CustomUser = get_user_model()

# Web (MVT) views
from django.shortcuts import render, redirect
from django.contrib.auth.views import LogoutView  # noqa: F401 (imported for URL wiring)
from .forms import PatientRegistrationForm, LabRegistrationForm, PatientProfileForm, LaboratoryProfileForm, LoginForm
from django.db import transaction
from appointments.forms import AppointmentBookingForm
from appointments.models import Appointment
from lab_work.models import Report
from tests.models import LabTest
from django.views.decorators.http import require_GET
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.db.models import Q
from django.utils import timezone
from datetime import datetime
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import HttpRequest
from django.views.generic import TemplateView, FormView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import authenticate, login


class PatientLoginView(FormView):
    template_name = "registration/login_patient.html"
    form_class = LoginForm
    success_url = reverse_lazy("users:patient-dashboard")

    def form_valid(self, form):
        email = form.cleaned_data.get("email")
        password = form.cleaned_data.get("password")
        try:
            user = CustomUser.objects.get(email__iexact=email)
        except CustomUser.DoesNotExist:
            form.add_error(None, "Invalid email or password")
            return self.form_invalid(form)
        if user.role != CustomUser.Roles.PATIENT:
            form.add_error(None, "This login is for patients. Use the lab login page.")
            return self.form_invalid(form)
        user_auth = authenticate(self.request, username=user.email, password=password)
        if user_auth is None:
            form.add_error(None, "Invalid email or password")
            return self.form_invalid(form)
        login(self.request, user_auth)
        return super().form_valid(form)


class LabLoginView(FormView):
    template_name = "registration/login_lab.html"
    form_class = LoginForm
    success_url = reverse_lazy("users:lab-dashboard")

    def form_valid(self, form):
        email = form.cleaned_data.get("email")
        password = form.cleaned_data.get("password")
        try:
            user = CustomUser.objects.get(email__iexact=email)
        except CustomUser.DoesNotExist:
            form.add_error(None, "Invalid email or password")
            return self.form_invalid(form)
        if user.role != CustomUser.Roles.LABORATORY:
            form.add_error(None, "This login is for labs. Use the patient login page.")
            return self.form_invalid(form)
        # Block login until the lab is verified by admin
        lab = getattr(user, "laboratory", None)
        if not lab or not lab.is_verified:
            form.add_error(None, "Your laboratory account is pending admin approval.")
            return self.form_invalid(form)
        user_auth = authenticate(self.request, username=user.email, password=password)
        if user_auth is None:
            form.add_error(None, "Invalid email or password")
            return self.form_invalid(form)
        login(self.request, user_auth)
        return super().form_valid(form)


class RegisterPatientView(FormView):
    template_name = "registration/register_patient.html"
    form_class = PatientRegistrationForm
    success_url = reverse_lazy("users:login_patient")

    def form_valid(self, form):
        with transaction.atomic():
            user = CustomUser.objects.create_user(
                email=form.cleaned_data["email"],
                first_name=form.cleaned_data["first_name"],
                middle_name=form.cleaned_data.get("middle_name", ""),
                last_name=form.cleaned_data["last_name"],
                password=form.cleaned_data["password"],
                role=CustomUser.Roles.PATIENT,
            )
            from .models import PatientProfile
            PatientProfile.objects.create(
                user=user,
                date_of_birth=form.cleaned_data["date_of_birth"],
                phone_number=form.cleaned_data["phone_number"],
                gender=form.cleaned_data["gender"],
                address_line=form.cleaned_data["address_line"],
                city=form.cleaned_data["city"],
                district=form.cleaned_data["district"],
                state=form.cleaned_data["state"],
                pincode=form.cleaned_data["pincode"],
            )
        messages.success(self.request, "Registration successful. You can now log in.")
        return super().form_valid(form)


class RegisterLabView(FormView):
    template_name = "registration/register_lab.html"
    form_class = LabRegistrationForm
    success_url = reverse_lazy("users:login_lab")

    def post(self, request, *args, **kwargs):
        # Ensure FILES are included
        self.object = None
        form = self.get_form()
        if form.is_valid():
            return self.form_valid(form)
        return self.form_invalid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        if self.request.method in ["POST", "PUT"]:
            kwargs.update({"files": self.request.FILES})
        return kwargs

    def form_valid(self, form):
        with transaction.atomic():
            user = CustomUser.objects.create_user(
                email=form.cleaned_data["email"],
                first_name=form.cleaned_data["first_name"],
                middle_name=form.cleaned_data.get("middle_name", ""),
                last_name=form.cleaned_data["last_name"],
                password=form.cleaned_data["password"],
                role=CustomUser.Roles.LABORATORY,
            )
            Laboratory.objects.create(
                owner=user,
                name=form.cleaned_data["lab_name"],
                address_line=form.cleaned_data["lab_address_line"],
                city=form.cleaned_data["city"],
                district=form.cleaned_data["district"],
                state=form.cleaned_data["state"],
                pincode=form.cleaned_data["pincode"],
                phone_number=form.cleaned_data.get("phone_number", ""),
                license_document=form.cleaned_data.get("license_document"),
            )
        messages.success(self.request, "Registration successful. You can now log in.")
        return super().form_valid(form)


class RoleRequiredMixin(LoginRequiredMixin):
    required_role = None

    def dispatch(self, request, *args, **kwargs):
        role = getattr(request.user, "role", None)
        if self.required_role is not None and role != self.required_role:
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)


class PatientDashboardView(RoleRequiredMixin, TemplateView):
    template_name = "dashboards/patient_dashboard.html"
    required_role = CustomUser.Roles.PATIENT

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        appointments = (
            Appointment.objects.filter(patient=self.request.user)
            .select_related("lab")
            .prefetch_related("tests")
            .order_by("-appointment_datetime")
        )
        # Ensure totals are up to date for display
        from decimal import Decimal
        from billing.models import Invoice
        for appt in appointments:
            computed = sum([t.price for t in appt.tests.all()], start=Decimal("0"))
            if appt.total_amount != computed:
                appt.total_amount = computed
                appt.save(update_fields=["total_amount"]) 
                # Keep invoice in sync
                try:
                    inv = appt.invoice
                except Invoice.DoesNotExist:
                    inv = None
                if inv is not None and inv.amount != computed:
                    inv.amount = computed
                    inv.save(update_fields=["amount"]) 
        
        # Get home collection requests
        from appointments.models import HomeCollection
        home_collections = (
            HomeCollection.objects.filter(patient=self.request.user)
            .select_related("lab")
            .prefetch_related("tests")
            .order_by("-created_at")
        )
        
        reports = (
            Report.objects.filter(sample__appointment__patient=self.request.user)
            .select_related("sample__appointment__lab")
        )
        # Labs with optional search query (supports 'query' param)
        q = self.request.GET.get("query", "").strip()
        labs = Laboratory.objects.filter(is_verified=True)
        if q:
            labs = labs.filter(
                Q(name__icontains=q) | Q(city__icontains=q) | Q(district__icontains=q)
            )
        context.update({
            "appointments": appointments,
            "home_collections": home_collections,
            "reports": reports,
            "form": AppointmentBookingForm(),
            "labs": labs,
            "q": q,
        })
        return context

    def post(self, request, *args, **kwargs):
        lab_id = request.POST.get("lab_id")
        appt_dt_raw = request.POST.get("appointment_datetime")
        test_ids = request.POST.getlist("tests")
        if lab_id and appt_dt_raw:
            try:
                lab = Laboratory.objects.get(id=lab_id, is_verified=True)
                appt_dt = datetime.fromisoformat(appt_dt_raw)
                if timezone.is_naive(appt_dt):
                    appt_dt = timezone.make_aware(appt_dt, timezone.get_current_timezone())
                appt = Appointment.objects.create(
                    patient=request.user,
                    lab=lab,
                    appointment_datetime=appt_dt,
                )
                total = 0
                if test_ids:
                    selected_tests = LabTest.objects.filter(id__in=test_ids, lab=lab)
                    appt.tests.set(selected_tests)
                    total = sum([t.price for t in selected_tests])
                appt.total_amount = total
                appt.save(update_fields=["total_amount"])
                # Sync invoice
                try:
                    from billing.models import Invoice
                    Invoice.objects.update_or_create(
                        appointment=appt,
                        defaults={"amount": appt.total_amount},
                    )
                except Exception:
                    pass
                return redirect("users:patient-dashboard")
            except Laboratory.DoesNotExist:
                pass
        return render(request, self.template_name, self.get_context_data())


@require_GET
def get_tests_for_lab(request, lab_id: int):
    tests = LabTest.objects.filter(lab_id=lab_id, is_available=True).select_related("master_test")
    html = render_to_string("partials/modal_test_list.html", {"lab_tests": tests})
    return HttpResponse(html)


class PatientProfileView(RoleRequiredMixin, FormView):
    template_name = "dashboards/patient_profile.html"
    form_class = PatientProfileForm
    required_role = CustomUser.Roles.PATIENT

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        profile = getattr(self.request.user, "patient_profile", None)
        kwargs.update({"instance": profile})
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.save()
        return redirect("users:patient-dashboard")


class PatientAppointmentsView(RoleRequiredMixin, TemplateView):
    template_name = "dashboards/patient_appointments.html"
    required_role = CustomUser.Roles.PATIENT

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from decimal import Decimal
        from billing.models import Invoice
        appts = Appointment.objects.filter(patient=self.request.user).prefetch_related("tests").order_by("-appointment_datetime")
        for appt in appts:
            computed = sum([t.price for t in appt.tests.all()], start=Decimal("0"))
            if appt.total_amount != computed:
                appt.total_amount = computed
                appt.save(update_fields=["total_amount"]) 
                try:
                    inv = appt.invoice
                except Invoice.DoesNotExist:
                    inv = None
                if inv is not None and inv.amount != computed:
                    inv.amount = computed
                    inv.save(update_fields=["amount"]) 
        context.update({"appointments": appts})
        return context


class LabProfileView(RoleRequiredMixin, FormView):
    template_name = "dashboards/lab_profile.html"
    form_class = LaboratoryProfileForm
    required_role = CustomUser.Roles.LABORATORY

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update({"instance": getattr(self.request.user, "laboratory", None), "files": self.request.FILES or None})
        return kwargs

    def form_valid(self, form):
        form.save()
        return redirect("users:lab-dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"lab": getattr(self.request.user, "laboratory", None)})
        return context


class LabManageAppointmentsView(RoleRequiredMixin, TemplateView):
    template_name = "dashboards/lab_appointments.html"
    required_role = CustomUser.Roles.LABORATORY

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        lab = getattr(self.request.user, "laboratory", None)
        appts = Appointment.objects.filter(lab=lab).order_by("-appointment_datetime")
        pending = appts.filter(status=Appointment.Status.PENDING)
        context.update({"appointments": appts, "pending": pending, "lab": lab})
        return context


class LabManageSamplesView(RoleRequiredMixin, TemplateView):
    template_name = "dashboards/lab_samples.html"
    required_role = CustomUser.Roles.LABORATORY

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from lab_work.models import Sample
        lab = getattr(self.request.user, "laboratory", None)
        samples = Sample.objects.filter(appointment__lab=lab).select_related("appointment")
        context.update({"samples": samples, "lab": lab})
        return context


class LabDashboardView(RoleRequiredMixin, TemplateView):
    template_name = "dashboards/lab_dashboard.html"
    required_role = CustomUser.Roles.LABORATORY

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        lab = getattr(self.request.user, "laboratory", None)
        from lab_work.models import Sample
        from appointments.models import Appointment
        from labs.views import LabAnalyticsAPIView
        appts = Appointment.objects.filter(lab=lab).order_by("-appointment_datetime")
        pending = appts.filter(status=Appointment.Status.PENDING)
        samples = Sample.objects.filter(appointment__lab=lab).select_related("appointment")
        analytics_view = LabAnalyticsAPIView()
        analytics_view.request = self.request
        analytics = analytics_view.get(self.request).data
        context.update({
            "lab": lab,
            "appointments": appts,
            "pending": pending,
            "samples": samples,
            "analytics": analytics,
        })
        return context


class DashboardRedirectView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest):
        role = getattr(request.user, "role", None)
        if role == CustomUser.Roles.PATIENT:
            return redirect("users:patient-dashboard")
        if role == CustomUser.Roles.LABORATORY:
            lab = getattr(request.user, "laboratory", None)
            if lab and lab.is_verified:
                return redirect("users:lab-dashboard")
            return render(request, "dashboards/pending_approval.html")
        return redirect("home")


