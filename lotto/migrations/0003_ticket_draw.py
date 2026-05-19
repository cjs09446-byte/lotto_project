# Generated for lotto assignment feature completion.

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("lotto", "0002_alter_guess_id_alter_ticket_id"),
    ]

    operations = [
        migrations.AddField(
            model_name="ticket",
            name="draw",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="tickets",
                to="lotto.guess",
            ),
        ),
    ]
