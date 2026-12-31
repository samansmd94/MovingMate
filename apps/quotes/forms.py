import unicodedata

import phonenumbers
from django import forms
from django.core.validators import RegexValidator
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext_lazy

from .models import QuoteRequest


class QuoteForm(forms.ModelForm):
    phone = forms.CharField(
        label=_("Phone"),
        max_length=32,
        widget=forms.TextInput(
            attrs={
                "type": "tel",
                "autocomplete": "tel",
                "dir": "ltr",
                "placeholder": "+1 604 555 0142",
            }
        ),
        validators=[
            RegexValidator(r"^\+?[0-9 .()\-]+$", _("Enter a valid phone number."))
        ],
    )
    acknowledge = forms.BooleanField(
        label=_(
            "I agree to be contacted about this request and have read the demo privacy notice."
        )
    )

    class Meta:
        model = QuoteRequest
        fields = [
            "full_name",
            "phone",
            "email",
            "moving_date",
            "pickup_address",
            "dropoff_address",
            "moving_details",
        ]
        labels = {
            "full_name": _("Full name"),
            "email": _("Email"),
            "pickup_address": _("Pickup address"),
            "moving_details": _("Moving details"),
            "dropoff_address": _("Destination address"),
            "moving_date": _("Preferred moving date"),
        }
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(
                attrs={
                    "autocomplete": "email",
                    "dir": "ltr",
                    "placeholder": "name@example.test",
                }
            ),
            "moving_date": forms.DateInput(
                attrs={"type": "date", "dir": "ltr"}, format="%Y-%m-%d"
            ),
            "moving_details": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["acknowledge"].widget.attrs["aria-describedby"] = "privacy"
        self.fields["moving_date"].widget.attrs["aria-describedby"] = "date-help"
        for field in self.fields.values():
            if field.required:
                field.error_messages["required"] = _("This field is required.")
        for name in (
            "full_name",
            "email",
            "pickup_address",
            "dropoff_address",
            "moving_details",
        ):
            self.fields[name].error_messages["max_length"] = ngettext_lazy(
                "Use at most %(limit_value)d character.",
                "Use at most %(limit_value)d characters.",
                "limit_value",
            )
        self.fields["email"].error_messages["invalid"] = _(
            "Enter a valid email address."
        )
        self.fields["moving_date"].error_messages["invalid"] = _("Enter a valid date.")

    def clean_full_name(self):
        name = self.cleaned_data["full_name"]
        if any(unicodedata.category(char) == "Cc" for char in name):
            raise forms.ValidationError(_("Remove control characters from the name."))
        return name

    def clean_email(self):
        local, domain = self.cleaned_data["email"].rsplit("@", 1)
        return f"{local}@{domain.lower()}"

    def clean_phone(self):
        phone = self.cleaned_data["phone"]

        try:
            number = phonenumbers.parse(phone, "CA")
        except phonenumbers.NumberParseException:
            raise forms.ValidationError(
                _("Enter a valid phone number, including your area code.")
            ) from None

        if not phonenumbers.is_valid_number(
            number
        ) or phonenumbers.region_code_for_number(number) not in {"CA", "US"}:
            raise forms.ValidationError(_("Enter a valid Canadian or US phone number."))

        return phonenumbers.format_number(
            number,
            phonenumbers.PhoneNumberFormat.E164,
        )

    def clean_moving_date(self):
        date = self.cleaned_data["moving_date"]
        if date < timezone.localdate():
            raise forms.ValidationError(
                _("Choose today or a future date in Vancouver.")
            )
        return date


class StatusForm(forms.Form):
    status = forms.ChoiceField(choices=QuoteRequest.Status.choices)
