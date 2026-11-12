from django.contrib.auth.tokens import PasswordResetTokenGenerator


class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    key_salt = "api.email_verification"


email_verification_token = EmailVerificationTokenGenerator()
