# Generated manually to fix missing kind column

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('messaging', '0005_alter_notification_message'),
    ]

    operations = [
        migrations.RunSQL(
            sql="ALTER TABLE messaging_notification ADD COLUMN IF NOT EXISTS kind VARCHAR(50) DEFAULT 'message';",
            reverse_sql="ALTER TABLE messaging_notification DROP COLUMN IF EXISTS kind;",
        ),
    ]

