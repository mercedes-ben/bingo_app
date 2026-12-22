from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

from phonenumber_field.modelfields import PhoneNumberField
from phonenumber_field.validators import validate_international_phonenumber
from .validators import validate_gb_phone_number

from colorfield.fields import ColorField

from django.contrib.staticfiles.storage import staticfiles_storage
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.conf import settings
from django.urls import reverse, reverse_lazy


class AccountManager(BaseUserManager):
    use_in_migrations = True

    def format_user(self, user, phone_number):
        #fetch the exact field with attr. clean() parses and runs validators
        phone_number_field = self.model._meta.get_field('phone_number').clean(phone_number, None)

        user.phone_number = phone_number_field
        user.username = phone_number_field.as_e164
        return user
        
    def create_user(self, name, phone_number, password=None, **extra_fields):
        if not name:
            raise ValueError('Name required')
        if not phone_number:
            raise ValueError('Phone number required')

        user = self.model(name=name, **extra_fields)
        self.format_user(user, phone_number)
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('Username required')

        extra_fields.update({'is_staff': True, 'is_superuser': True, 'is_active': True})

        user = self.model(username=username, name=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        return user


class Account(AbstractUser):
    """
    Superusers can have a text username and no phone number.
    Regular users must have a phone number, which is used as their username.
    is_active is False by default for regular users, and is set to True when they set their password using an invitation link.
    """

    username = models.CharField(max_length=20, unique=True)
    phone_number = PhoneNumberField(unique=True, null=True, validators=[validate_international_phonenumber, validate_gb_phone_number])
    name = models.CharField(max_length=50, null=True)
    is_active = models.BooleanField(default=False)
    date_activated = models.DateTimeField(default=None, null=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, blank=True)

    objects = AccountManager()
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    def get_profile_picture_url(self):
        if self.profile_picture:
            return self.profile_picture.url
        return staticfiles_storage.url('default_pfp.jpg')

    def create_invite_link(self):
        if self.pk is None:
            raise ValueError("Account must be saved first")
        if self.is_active:
            raise ValueError("Account already active")

        token = default_token_generator.make_token(self)
        uidb64 = urlsafe_base64_encode(force_bytes(self.pk))

        path = settings.BASE_URL + reverse('accounts:password_setup', kwargs={'uidb64': uidb64, 'token': token}).lstrip('/')

        return path

    def get_absolute_url(self):
        return reverse_lazy('accounts:profile', kwargs={'pk': self.pk})

    class Meta:
        verbose_name = 'Account'
 
    def __str__(self):
        return self.name or self.username

class Team(models.Model):
    team_name = models.CharField(max_length=50, unique=True)
    colour = ColorField(default=None, null=True, format='rgb')

    def get_absolute_url(self):
        return reverse_lazy('accounts:team', kwargs={'pk': self.pk})

    def __str__(self):
        return self.team_name

    class Meta:
        verbose_name = 'Team'

class TeamMembership(models.Model):
    account = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='membership')
    team = models.ForeignKey(Team, on_delete=models.PROTECT, related_name='membership')

    def __str__(self):
        return f'{self.team} - {self.account}'

    class Meta:
        verbose_name = 'Team membership'