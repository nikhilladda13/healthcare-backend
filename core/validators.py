from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    regex=r"^\+?[0-9]{10,15}$",
    message="Phone number must contain 10-15 digits, optionally starting with '+'.",
)
