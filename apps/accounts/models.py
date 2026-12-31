from uuid import uuid4

from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import UserManager as DjangoUserManager
from django.core.validators import RegexValidator
from django.db import models


class UserManager(DjangoUserManager):
    def get_by_natural_key(self, username):
        return super().get_by_natural_key(self.model.normalize_username(username))

    async def aget_by_natural_key(self, username):
        return await super().aget_by_natural_key(
            self.model.normalize_username(username)
        )


class User(AbstractUser):
    username = models.CharField(
        max_length=150,
        unique=True,
        db_collation="C",
        validators=[
            RegexValidator(
                r"\A[A-Za-z0-9@.+_-]+\Z",
                "Use letters A–Z, digits, or @ . + - _ in staff usernames.",
            ),
        ],
    )
    objects = UserManager()

    class Meta(AbstractUser.Meta):
        constraints = [
            models.CheckConstraint(
                condition=models.Q(username__regex=r"^[a-z0-9@.+_-]+$"),
                name="accounts_user_username_canonical",
            ),
        ]

    @classmethod
    def normalize_username(cls, username):
        return super().normalize_username(username).lower()

    def save(self, *args, **kwargs):
        self.username = self.normalize_username(self.username)
        return super().save(*args, **kwargs)


class StaffFactor(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="staff_factor"
    )
    encrypted_secret = models.BinaryField()
    enrolled_at = models.DateTimeField(null=True)
    last_step = models.BigIntegerField(default=-1)
    generation = models.UUIDField(default=uuid4)


class RecoveryCode(models.Model):
    factor = models.ForeignKey(
        StaffFactor, on_delete=models.CASCADE, related_name="codes"
    )
    digest = models.CharField(max_length=128)
    consumed_at = models.DateTimeField(null=True)


class AuditEvent(models.Model):
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=40)
    target = models.PositiveBigIntegerField(null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    @classmethod
    def record(cls, actor, action, target=None):
        cls.objects.create(actor=actor, action=action, target=target)
