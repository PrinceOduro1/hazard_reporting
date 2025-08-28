from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import IncidentReport

@admin.register(IncidentReport)
class IncidentReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'department', 'location', 'date_reported', 'status')
    list_filter = ('department', 'location', 'status', 'date_reported')
    search_fields = ('name', 'department', 'location', 'description', 'action_taken')
    readonly_fields = ('id', 'date_reported', 'photo')  # Prevents accidental edits

    fieldsets = (
        (None, {
            'fields': (
                'id', 'name', 'department', 'location',
                'description', 'action_taken', 'photo',
                'date_reported', 'status'
            )
        }),
    )
