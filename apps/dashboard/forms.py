from django import forms

from apps.quotes.models import QuoteRequest


class Filters(forms.Form):
    q = forms.CharField(
        label="Name, reference, phone or email", max_length=150, required=False
    )
    status = forms.ChoiceField(
        choices=[("", "All statuses"), *QuoteRequest.Status.choices], required=False
    )
    start = forms.DateField(
        label="Submitted from",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    end = forms.DateField(
        label="Submitted through",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    attention = forms.BooleanField(label="Notification issues only", required=False)

    def clean(self):
        data = super().clean()
        if data.get("start") and data.get("end") and data["start"] > data["end"]:
            self.add_error("end", "Choose an end date on or after the start date.")
        return data


class NoteForm(forms.Form):
    body = forms.CharField(
        label="Internal note", max_length=2000, widget=forms.Textarea(attrs={"rows": 3})
    )
