from django.contrib import admin
from .models import IncidentReport

@admin.register(IncidentReport)
class IncidentReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'department', 'location', 'responsible_department', 'date_reported', 'status')
    list_filter = ('department', 'location', 'responsible_department', 'status', 'date_reported')
    search_fields = ('name', 'department', 'location', 'description', 'action_taken', 'responsible_department')
    readonly_fields = ('id', 'date_reported', 'photo')  # Prevents accidental edits

    fieldsets = (
        (None, {
            'fields': (
                'id', 'name', 'department', 'location',
                'description', 'action_taken', 'responsible_department', 'photo',
                'date_reported', 'status'
            )
        }),
    )
