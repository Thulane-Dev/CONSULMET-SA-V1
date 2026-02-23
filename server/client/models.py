from django.db import models
import uuid
from django.core.validators import EmailValidator

# Create your models here.


class TeamModel(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    full_name = models.CharField(max_length=200, null=True, blank=True)
    role = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    office = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(unique=True, validators=[EmailValidator()])
    qualifications = models.CharField(max_length=200, null=True, blank=True)
    qr_code = models.ImageField(
        null=True, blank=True, upload_to='qr_code/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name
