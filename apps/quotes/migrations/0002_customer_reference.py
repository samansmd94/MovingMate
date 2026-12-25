from django.db import migrations, models

from apps.quotes.models import generate_customer_reference


def backfill(apps, schema_editor):
    quotes = apps.get_model("quotes", "QuoteRequest").objects.using(
        schema_editor.connection.alias
    )
    used = set()
    for pk in quotes.values_list("pk", flat=True).iterator():
        for _ in range(5):
            reference = generate_customer_reference()
            if reference not in used:
                quotes.filter(pk=pk).update(customer_reference=reference)
                used.add(reference)
                break
        else:
            raise RuntimeError("Could not allocate a unique quote reference.")


class Migration(migrations.Migration):
    dependencies = [("quotes", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="quoterequest",
            name="customer_reference",
            field=models.CharField(max_length=11, editable=False, null=True),
        ),
        migrations.RunPython(backfill, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="quoterequest",
            name="customer_reference",
            field=models.CharField(
                max_length=11, editable=False, default=generate_customer_reference
            ),
        ),
        migrations.AddConstraint(
            model_name="quoterequest",
            constraint=models.UniqueConstraint(
                fields=["customer_reference"], name="quote_customer_reference_unique"
            ),
        ),
    ]
