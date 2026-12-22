from django.contrib import admin

from .models import SalesLead, ServiceCase


class RequestQueueAdmin(admin.ModelAdmin):
    """Временная очередь менеджера: только просмотр, до появления CRM (ALAU-11)."""

    date_hierarchy = "created_at"
    search_fields = ["name", "phone", "email", "organization"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="номер", ordering="pk")
    def number(self, obj):
        return obj.number


@admin.register(SalesLead)
class SalesLeadAdmin(RequestQueueAdmin):
    list_display = ["number", "created_at", "name", "phone", "city", "language"]
    list_filter = ["customer_type", "language"]


@admin.register(ServiceCase)
class ServiceCaseAdmin(RequestQueueAdmin):
    list_display = [
        "number", "created_at", "service_type", "name", "phone", "city", "language",
    ]
    list_filter = ["service_type", "customer_type", "language"]
