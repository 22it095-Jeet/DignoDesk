from django.contrib import admin

from .models import MasterTest, LabTest


@admin.register(MasterTest)
class MasterTestAdmin(admin.ModelAdmin):
    list_display = ("name", "short_name", "category")
    list_filter = ("category",)
    search_fields = ("name", "short_name", "category")


@admin.register(LabTest)
class LabTestAdmin(admin.ModelAdmin):
    list_display = ("lab", "master_test", "price", "is_available")
    list_filter = ("is_available", "lab")
    search_fields = ("lab__name", "master_test__name", "master_test__short_name")


