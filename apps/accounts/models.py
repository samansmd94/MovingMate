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
