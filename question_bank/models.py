from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

class QuestionSet(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('disabled', 'Disabled'),
    ]
    name = models.CharField(max_length=100)
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='active')

    def __str__(self):
        return self.name

class Question(models.Model):
    ANSWER_TYPE_CHOICES = [
        ('yes_no', 'Yes or No Type'),
        ('standard_phq_gad', 'Standard PHQ GAD Type'),
        ('open_ended', 'Open Ended Type'),
    ]
    question_set = models.ForeignKey(QuestionSet, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    answer_type = models.CharField(max_length=25, choices=ANSWER_TYPE_CHOICES)
    icon = models.ImageField(upload_to='question_icons/', null=True, blank=True)

    def __str__(self):
        return self.text

class AnswerOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    option = models.CharField(max_length=255)
    points = models.IntegerField(null=True, blank=True)  # Allow null for open-ended questions

    def __str__(self):
        return f"{self.option} ({'N/A' if self.points is None else self.points} points)"

class TestTypeQuestionSet(models.Model):
    test_type = models.ForeignKey('TestType', on_delete=models.CASCADE)
    question_set = models.ForeignKey('QuestionSet', on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        unique_together = ('test_type', 'question_set')

class TestType(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('disabled', 'Disabled'),
    ]
    name = models.CharField(max_length=100)
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='active')
    question_sets = models.ManyToManyField('QuestionSet', through='TestTypeQuestionSet', related_name='test_types')

    def __str__(self):
        return self.name

@receiver(post_save, sender=Question)
def create_answer_options(sender, instance, **kwargs):
    if instance.answer_type == 'yes_no':
        AnswerOption.objects.get_or_create(question=instance, option='No', defaults={'points': 0})
        AnswerOption.objects.get_or_create(question=instance, option='Yes', defaults={'points': 1})
    elif instance.answer_type == 'standard_phq_gad':
        options = [
            ('Not at all', 0),
            ('Several days', 1),
            ('More than half the days', 2),
            ('Nearly every day', 3),
        ]
        for option_text, points in options:
            AnswerOption.objects.get_or_create(question=instance, option=option_text, defaults={'points': points})






# ASSIST-specific Question Set, predefined and non-editable
class ASSISTQuestionSet(models.Model):
    name = models.CharField(max_length=100, default='ASSIST', editable=False)
    status = models.CharField(max_length=25, choices=[('active', 'Active')], default='active', editable=False)

    def save(self, *args, **kwargs):
        self.name = 'ASSIST'  # Ensure the name always remains 'ASSIST'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

# ASSIST-specific Question Model
class ASSISTQuestion(models.Model):
    question_set = models.ForeignKey(ASSISTQuestionSet, related_name='assist_questions', on_delete=models.CASCADE)
    text = models.TextField()
    # No need for answer_type as ASSIST questions have a standardized response structure

    def __str__(self):
        return self.text

# ASSIST-specific Answer Option Model
class ASSISTAnswerOption(models.Model):
    question = models.ForeignKey(ASSISTQuestion, related_name='answers', on_delete=models.CASCADE)
    option = models.CharField(max_length=255)  # Options like Never, Once or twice, etc.
    points = models.IntegerField()  # ASSIST scoring is predefined and tied to each option directly

    def __str__(self):
        return f"{self.option} ({self.points} points)"