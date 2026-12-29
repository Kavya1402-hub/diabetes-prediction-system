import uuid
from django.conf import settings
from django.db import migrations, models

def pk():
    return ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID"))

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel("Profile", [pk(),
            ("name_enc", models.BinaryField()),
            ("user", models.OneToOneField(on_delete=models.CASCADE, to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel("Record", [
            ("id", models.UUIDField(default=uuid.uuid4, primary_key=True, serialize=False)),
            ("created", models.DateTimeField(auto_now_add=True)),
            ("data_enc", models.BinaryField()),
            ("tx_hash", models.CharField(blank=True, max_length=80)),
            ("user", models.ForeignKey(on_delete=models.CASCADE, to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel("AuditLog", [pk(),
            ("user_ref", models.IntegerField()),
            ("action", models.CharField(max_length=40)),
            ("record_ref", models.UUIDField(null=True)),
            ("created", models.DateTimeField(auto_now_add=True))]),
    ]
