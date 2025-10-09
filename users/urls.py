from django.urls import path

from .views import (
    PatientLoginView,
    LabLoginView,
    RegisterPatientView,
    RegisterLabView,
    PatientDashboardView,
    LabDashboardView,
    PatientProfileView,
    PatientAppointmentsView,
    LabProfileView,
    LabManageAppointmentsView,
    LabManageSamplesView,
    get_tests_for_lab,
)
from django.contrib.auth.views import LogoutView


app_name = "users"

urlpatterns: list = [
    # Web auth (split logins)
    path("login/patient/", PatientLoginView.as_view(), name="login_patient"),
    path("login/lab/", LabLoginView.as_view(), name="login_lab"),
    path("register/patient/", RegisterPatientView.as_view(), name="register_patient"),
    path("register/lab/", RegisterLabView.as_view(), name="register_lab"),
    path("logout/", LogoutView.as_view(), name="logout"),

    # Dashboards
    path("dashboard/patient/", PatientDashboardView.as_view(), name="patient-dashboard"),
    path("get-lab-tests/<int:lab_id>/", get_tests_for_lab, name="get_tests_for_lab"),
    path("dashboard/lab/", LabDashboardView.as_view(), name="lab-dashboard"),

    # Patient sub-pages
    path("dashboard/patient/profile/", PatientProfileView.as_view(), name="patient-profile"),
    path("dashboard/patient/appointments/", PatientAppointmentsView.as_view(), name="patient-appointments"),

    # Lab sub-pages
    path("dashboard/lab/profile/", LabProfileView.as_view(), name="lab-profile"),
    path("dashboard/lab/appointments/", LabManageAppointmentsView.as_view(), name="lab-appointments-web"),
    path("dashboard/lab/samples/", LabManageSamplesView.as_view(), name="lab-samples"),
]


