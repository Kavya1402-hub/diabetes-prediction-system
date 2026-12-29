import uuid
from django.conf import settings
from django.db import models

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, models.CASCADE)
    name_enc = models.BinaryField()

class Record(models.Model):
    """Test values and prediction, encrypted together."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)
    data_enc = models.BinaryField()
    tx_hash = models.CharField(max_length=80, blank=True)

class AuditLog(models.Model):
    user_ref = models.IntegerField()
    action = models.CharField(max_length=40)
    record_ref = models.UUIDField(null=True)
    created = models.DateTimeField(auto_now_add=True)
