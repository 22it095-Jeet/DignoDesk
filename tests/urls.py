from django.urls import path

from .views import MasterTestListView, LabTestManageAPIView


app_name = "tests"

urlpatterns: list = [
    path("master-list/", MasterTestListView.as_view(), name="master-list"),
    path("manage/", LabTestManageAPIView.as_view(), name="manage"),
]


