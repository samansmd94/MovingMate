import phonenumbers
from django import forms
from django.core.validators import RegexValidator
from django.utils import timezone

from .models import QuoteRequest


class QuoteForm(forms.ModelForm):
    phone = forms.CharField(
        max_length=32,
        widget=forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
        validators=[
            RegexValidator(r"^\+?[0-9 .()\-]+$", "Enter a valid phone number.")
        ],
    )
    acknowledge = forms.BooleanField(
        label="I agree to be contacted about this request and have read the demo privacy notice."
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
            "dropoff_address": "Destination address",
            "moving_date": "Preferred moving date",
        }
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "moving_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "moving_details": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"]

        try:
            number = phonenumbers.parse(phone, "CA")
        except phonenumbers.NumberParseException:
            raise forms.ValidationError(
                "Enter a valid phone number, including your area code."
            ) from None

        if not phonenumbers.is_valid_number(
            number
        ) or phonenumbers.region_code_for_number(number) not in {"CA", "US"}:
            raise forms.ValidationError("Enter a valid Canadian or US phone number.")

        return phonenumbers.format_number(
            number,
            phonenumbers.PhoneNumberFormat.E164,
        )

    def clean_moving_date(self):
        date = self.cleaned_data["moving_date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Choose today or a future date in Vancouver.")
        return date


class StatusForm(forms.Form):
    status = forms.ChoiceField(choices=QuoteRequest.Status.choices)
