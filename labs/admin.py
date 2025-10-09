from django.contrib import admin

from .models import Laboratory


@admin.register(Laboratory)
class LaboratoryAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "is_verified")
    list_editable = ("is_verified",)
    search_fields = ("name", "owner__username", "owner__email")
    list_filter = ("is_verified",)


