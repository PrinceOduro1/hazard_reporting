from django.db import models
from django.contrib.auth.models import User
import random
import string
# Create your models here.
import uuid
from django.utils import timezone

class IncidentReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tracking_id = models.CharField(max_length=20, unique=True, blank=True)  # <-- New field
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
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
    responsible_department = models.CharField(max_length=50, blank=True, null=True)




    def save(self, *args, **kwargs):
        if not self.tracking_id:
            prefix = "KON"
            while True:
                unique_part = ''.join(random.choices(string.digits, k=8))  # 5 random digits
                new_id = f"{prefix}{unique_part}"
                if not IncidentReport.objects.filter(tracking_id=new_id).exists():
                    self.tracking_id = new_id
                    break

        # If status is 'Resolved' and completed_on not set, set it
        if self.status.lower() == "resolved" and self.completed_on is None:
            self.completed_on = timezone.now()
        elif self.status.lower() != "resolved":
            self.completed_on = None

        super().save(*args, **kwargs)


    def __str__(self):
        return f"{self.tracking_id} - {self.location}"
