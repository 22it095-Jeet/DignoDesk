from django.urls import path
from .views import (
    BookAppointmentView, MyAppointmentsView, LabAppointmentsView, 
    approve_appointment, BookHomeCollectionView, 
    ManageHomeCollectionsView, schedule_home_collection, get_tests_for_lab,
    reject_appointment, reject_home_collection, cancel_appointment_patient
)


app_name = "appointments"

urlpatterns = [
    path("book/", BookAppointmentView.as_view(), name="book"),
    path("my-appointments/", MyAppointmentsView.as_view(), name="my-appointments"),
    path("labs/my-appointments/", LabAppointmentsView.as_view(), name="lab-appointments"),
    # removed deprecated get_lab_tests endpoint in favor of get-tests-for-lab/<lab_id>/
    path("approve/", approve_appointment, name="approve"),
    path("book-home-collection/", BookHomeCollectionView.as_view(), name="book-home-collection"),
    path("manage-home-collections/", ManageHomeCollectionsView.as_view(), name="manage-home-collections"),
    path("schedule-home-collection/", schedule_home_collection, name="schedule-home-collection"),
    path("get-tests-for-lab/<int:lab_id>/", get_tests_for_lab, name="get_tests_for_lab"),
    path("reject-appointment/", reject_appointment, name="reject-appointment"),
    path("reject-home-collection/", reject_home_collection, name="reject-home-collection"),
    path("cancel-appointment-patient/", cancel_appointment_patient, name="cancel-appointment-patient"),
]


