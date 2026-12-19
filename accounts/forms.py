from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm
from phonenumber_field.formfields import PhoneNumberField
from django.utils import timezone


class LoginForm(AuthenticationForm):
    username = PhoneNumberField(label = "Phone Number")

    def clean_username(self):
        phone_number = self.cleaned_data["username"]
        return phone_number.as_e164

    
class PasswordSetupForm(SetPasswordForm):
    def save(self, commit=True):
        self.user.is_active = True
        self.user.date_activated = timezone.now()
        return super().save(commit=commit)