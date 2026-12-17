from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from core.models import TimeStampedModel
from core.validators import phone_validator


class Doctor(TimeStampedModel):
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="doctors",
    )
    name = models.CharField(max_length=150)
    specialization = models.CharField(max_length=100)
    email = models.EmailField(unique=True)  # two doctors can't share an email
    phone = models.CharField(max_length=16, validators=[phone_validator], blank=True)
    experience_years = models.PositiveIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(70)]
    )
    hospital = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"Dr. {self.name} ({self.specialization})"
