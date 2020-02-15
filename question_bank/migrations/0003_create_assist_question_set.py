from django.db import migrations

def create_assist_question_set(apps, schema_editor):
    QuestionSet = apps.get_model('question_bank', 'QuestionSet')
    QuestionSet.objects.get_or_create(
        name='ASSIST',
        defaults={'status': 'active'}
    )

class Migration(migrations.Migration):

    dependencies = [
        ('question_bank', '0002_assistquestion_assistquestionset_assistansweroption_and_more'),
    ]

    operations = [
        migrations.RunPython(create_assist_question_set),
    ]
