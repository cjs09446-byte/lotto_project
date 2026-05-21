# Generated for simplifying the assignment scope.

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("lotto", "0003_ticket_draw"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="guess",
            name="bonus_number",
        ),
    ]
