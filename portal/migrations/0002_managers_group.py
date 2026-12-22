from django.db import migrations


def create_group(apps, schema_editor):
    apps.get_model("auth", "Group").objects.get_or_create(name="Managers")


class Migration(migrations.Migration):

    dependencies = [
        ("portal", "0001_initial"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        # Reverse keeps the group: it may already have members.
        migrations.RunPython(create_group, migrations.RunPython.noop),
    ]
