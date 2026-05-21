from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("portal", "0002_studentsubmission"),
    ]

    operations = [
        migrations.CreateModel(
            name="StudentMarks",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("subject1", models.PositiveIntegerField(default=0)),
                ("subject2", models.PositiveIntegerField(default=0)),
                ("subject3", models.PositiveIntegerField(default=0)),
                ("subject4", models.PositiveIntegerField(default=0)),
                ("subject5", models.PositiveIntegerField(default=0)),
                ("total", models.PositiveIntegerField(default=0, editable=False)),
                ("percentage", models.DecimalField(decimal_places=2, default=0, editable=False, max_digits=5)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "student",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="marks",
                        to="portal.student",
                    ),
                ),
            ],
            options={
                "ordering": ["student"],
            },
        ),
    ]
