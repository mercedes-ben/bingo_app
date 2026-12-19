from django.core.exceptions import ValidationError

def validate_gb_phone_number(phone_number):
    if phone_number.country_code != 44:
        raise ValidationError("Not a valid GB phone number")