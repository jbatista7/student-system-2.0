from django.contrib.auth.tokens import PasswordResetTokenGenerator
# https://docs.djangoproject.com/en/3.0/releases/3.0/#removed-private-python-2-compatibility-apis
# https://bobbyhadz.com/blog/python-importerror-cannot-import-name-six-from-django-utils
import six
import datetime


class TokenGenerator(PasswordResetTokenGenerator):
    def _make_hash_value(self, user, timestamp=datetime.datetime.now()):
        return (
            six.text_type(user.pk) + six.text_type(timestamp)
        )
account_activation_token = TokenGenerator()
