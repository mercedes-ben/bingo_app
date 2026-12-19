from datetime import datetime
from unittest import mock

from django.contrib import admin
from django.test import TestCase

from .admin import AccountAdmin
from .forms import PasswordSetupForm
from .models import Account


class AccountAdminTests(TestCase):
    def test_new_account_has_unusable_password(self):
        account = Account(name="Alice Example", phone_number="+442079460018")
        account_admin = AccountAdmin(Account, admin.site)

        account_admin.save_model(
            request=mock.Mock(),
            obj=account,
            form=mock.Mock(),
            change=False,
        )

        self.assertFalse(account.is_active)
        self.assertFalse(account.has_usable_password())


class AccountManagerTests(TestCase):
    def test_create_user_sets_account_fields_and_auth_state(self):
        phone_number = "+442079460018"

        account = Account.objects.create_user(
            name="Alice Example",
            phone_number=phone_number,
        )

        self.assertIsNotNone(account.pk)
        self.assertEqual(account.name, "Alice Example")
        self.assertEqual(account.phone_number.as_e164, phone_number)
        self.assertEqual(account.username, phone_number)
        self.assertIsNone(account.last_login)
        self.assertIs(account.is_superuser, False)
        self.assertFalse(account.is_active)
        self.assertFalse(account.has_usable_password())

        saved_account = Account.objects.get(pk=account.pk)
        self.assertEqual(saved_account.phone_number.as_e164, phone_number)
        self.assertEqual(saved_account.username, phone_number)

    def test_create_user_requires_name_and_phone_number(self):
        with self.assertRaisesMessage(ValueError, "Name required"):
            Account.objects.create_user(name="", phone_number="+442079460018")

        with self.assertRaisesMessage(ValueError, "Phone number required"):
            Account.objects.create_user(name="Alice Example", phone_number="")


class PasswordSetupFormTests(TestCase):
    def test_save_activates_account_and_records_datetime(self):
        account = Account.objects.create_user(
            name="Alice Example",
            phone_number="+442079460018",
        )
        form = PasswordSetupForm(
            user=account,
            data={
                "new_password1": "Gravel!Piano93-Cloud",
                "new_password2": "Gravel!Piano93-Cloud",
            },
        )

        self.assertTrue(form.is_valid(), form.errors)

        updated_account = form.save()

        self.assertTrue(updated_account.is_active)
        self.assertIsInstance(updated_account.date_activated, datetime)
        self.assertTrue(updated_account.has_usable_password())

        saved_account = Account.objects.get(pk=account.pk)
        self.assertTrue(saved_account.is_active)
        self.assertEqual(saved_account.date_activated, updated_account.date_activated)