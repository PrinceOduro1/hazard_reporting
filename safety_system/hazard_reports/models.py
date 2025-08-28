from django.db import models
from django.contrib.auth.models import User

# Create your models here.
import uuid
from django.utils import timezone

class IncidentReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tracking_id = models.CharField(max_length=20, unique=True, blank=True)  # <-- New field
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    description = models.TextField()
    action_taken = models.TextField()
    photo = models.ImageField(upload_to='incident_photos/', blank=True, null=True)
    date_reported = models.DateTimeField(auto_now_add=True)
    status = models.CharField(default='Submitted', max_length=50)
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_reports"
    )
    completed_on = models.DateTimeField(null=True, blank=True)


    def save(self, *args, **kwargs):
        if not self.tracking_id:
            # You can change "KON" to anything meaningful (e.g., branch/location prefix)
            prefix = "KON"
            count = IncidentReport.objects.count() + 1
            self.tracking_id = f"{prefix}{str(count).zfill(5)}"
        
        # If status is 'Resolved' and completed_on not set, set it
        if self.status.lower() == "resolved" and self.completed_on is None:
            self.completed_on = timezone.now()

        # If status is changed from Resolved to something else, clear completed_on
        elif self.status.lower() != "resolved":
            self.completed_on = None

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tracking_id} - {self.location}"
