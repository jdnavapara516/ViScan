from decimal import Decimal
from django.db import migrations


def forwards(apps, schema_editor):
    UserProfile = apps.get_model('core', 'UserProfile')
    Violation = apps.get_model('core', 'Violation')

    for profile in UserProfile.objects.all():
        try:
            # if stored as integer paise, convert to rupees
            val = profile.wallet_balance
            if isinstance(val, int) or (hasattr(val, 'as_tuple') and getattr(val, 'as_tuple').exponent < 0 and int(val) > 1000):
                # convert paise int to rupees
                profile.wallet_balance = (Decimal(int(val)) / Decimal(100)).quantize(Decimal('0.01'))
                profile.save()
        except Exception:
            # ignore conversion errors
            continue

    for v in Violation.objects.all():
        try:
            val = v.amount
            # If amount looks like a large integer (paise), convert
            if isinstance(val, int) or (hasattr(val, 'as_tuple') and getattr(val, 'as_tuple').exponent < 0 and int(val) > 1000):
                v.amount = (Decimal(int(val)) / Decimal(100)).quantize(Decimal('0.01'))
                v.save()
        except Exception:
            continue


def reverse(apps, schema_editor):
    UserProfile = apps.get_model('core', 'UserProfile')
    Violation = apps.get_model('core', 'Violation')

    for profile in UserProfile.objects.all():
        try:
            profile.wallet_balance = (Decimal(profile.wallet_balance) * Decimal(100)).quantize(Decimal('1'))
            profile.save()
        except Exception:
            continue

    for v in Violation.objects.all():
        try:
            v.amount = (Decimal(v.amount) * Decimal(100)).quantize(Decimal('1'))
            v.save()
        except Exception:
            continue


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0007_remove_userprofile_is_staff_and_more'),
    ]

    operations = [
        migrations.RunPython(forwards, reverse),
    ]
