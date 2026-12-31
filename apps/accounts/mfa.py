"""Staff MFA uses PyOTP for TOTP and Fernet for encryption at rest."""

from base64 import b64encode
from io import BytesIO
from secrets import token_hex

import pyotp
import qrcode
from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.utils import timezone

from .models import AuditEvent, RecoveryCode, StaffFactor


def cipher():
    return Fernet(settings.STAFF_MFA_KEY.encode())


def factor_for(user):
    return StaffFactor.objects.get_or_create(
        user=user,
        defaults={"encrypted_secret": cipher().encrypt(pyotp.random_base32().encode())},
    )[0]


def authenticator(factor):
    return pyotp.TOTP(cipher().decrypt(bytes(factor.encrypted_secret)).decode())


def enrollment(factor):
    totp = authenticator(factor)
    uri = totp.provisioning_uri(name=factor.user.username, issuer_name="MoveMate")
    png = BytesIO()
    qrcode.make(uri).save(png, format="PNG")
    return {"setup_key": totp.secret, "qr": b64encode(png.getvalue()).decode()}


@transaction.atomic
def verify(user, code):
    factor = StaffFactor.objects.select_for_update().get(user=user)
    now = timezone.now()
    step = int(now.timestamp()) // 30
    if code.isascii() and code.isdigit() and len(code) == 6:
        if step <= factor.last_step or not authenticator(factor).verify(
            code, for_time=now
        ):
            return None
        factor.last_step = step
        codes = []
        if not factor.enrolled_at:
            factor.enrolled_at = now
            codes = [token_hex(10) for _ in range(8)]
            RecoveryCode.objects.bulk_create(
                [
                    RecoveryCode(factor=factor, digest=make_password(value))
                    for value in codes
                ]
            )
            AuditEvent.record(user, "mfa_enrolled")
        factor.save(update_fields=["last_step", "enrolled_at"])
        return factor, codes
    if factor.enrolled_at and len(code) == 20 and code.isascii():
        for recovery in factor.codes.filter(consumed_at__isnull=True):
            if check_password(code, recovery.digest):
                recovery.consumed_at = now
                recovery.save(update_fields=["consumed_at"])
                AuditEvent.record(user, "recovery_used")
                return factor, []
    return None
