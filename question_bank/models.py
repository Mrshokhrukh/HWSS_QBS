from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.forms import ValidationError


class QuestionSet(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('disabled', 'Disabled'),
    ]
    name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=25, choices=STATUS_CHOICES, default='active')

    def __str__(self):
        return self.name


class Question(models.Model):
    ANSWER_TYPE_CHOICES = [
        ('yes_no', 'Yes or No Type'),
        ('standard_phq_gad', 'Standard PHQ GAD Type'),
        ('open_ended', 'Open Ended Type'),
    ]
    question_set = models.ForeignKey(
        QuestionSet, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    answer_type = models.CharField(max_length=25, choices=ANSWER_TYPE_CHOICES)
    icon = models.ImageField(
        upload_to='question_icons/', null=True, blank=True)

    def __str__(self):
        return self.text


class AnswerOption(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name='answers')
    option = models.CharField(max_length=255)
    # Allow null for open-ended questions
    points = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.option} ({'N/A' if self.points is None else self.points} points)"


class TestType(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('disabled', 'Disabled'),
    ]
    name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=25, choices=STATUS_CHOICES, default='active')
    question_sets = models.ManyToManyField(
        'QuestionSet', through='TestTypeQuestionSet', related_name='test_types')

    def __str__(self):
        return self.name


@receiver(post_save, sender=Question)
def create_answer_options(sender, instance, **kwargs):
    if instance.answer_type == 'yes_no':
        AnswerOption.objects.get_or_create(
            question=instance, option='No', defaults={'points': 0})
        AnswerOption.objects.get_or_create(
            question=instance, option='Yes', defaults={'points': 1})
    elif instance.answer_type == 'standard_phq_gad':
        options = [
            ('Not at all', 0),
            ('Several days', 1),
            ('More than half the days', 2),
            ('Nearly every day', 3),
        ]
        for option_text, points in options:
            AnswerOption.objects.get_or_create(
                question=instance, option=option_text, defaults={'points': points})


# Substance Model
class Substance(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class ASSISTQuestionSet(models.Model):
    name = models.CharField(max_length=100, default='ASSIST', editable=False)
    status = models.CharField(max_length=25, choices=[(
        'active', 'Active')], default='active', editable=False)

    def save(self, *args, **kwargs):
        self.name = 'ASSIST'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ASSISTQuestion(models.Model):
    question_set = models.ForeignKey(
        ASSISTQuestionSet, related_name='assist_questions', on_delete=models.CASCADE)
    text = models.TextField()

    def __str__(self):
        return self.text


class ASSISTAnswerOption(models.Model):
    question = models.ForeignKey(
        ASSISTQuestion, related_name='answers', on_delete=models.CASCADE)
    substance = models.ForeignKey(
        Substance, related_name='answers', on_delete=models.CASCADE)
    option = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.substance.name} - {self.option}"


class AgeGroup(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class AgeSpecificScoring(models.Model):
    answer_option = models.ForeignKey(
        ASSISTAnswerOption, related_name='age_scores', on_delete=models.CASCADE)
    age_group = models.ForeignKey(AgeGroup, on_delete=models.CASCADE)
    score = models.IntegerField()

    class Meta:
        unique_together = ('answer_option', 'age_group')

    def __str__(self):
        return f"{self.age_group.name} | {self.answer_option.option} | Score: {self.score}"


# class TestType(models.Model):
#     name = models.CharField(max_length=100)
#     status = models.CharField(max_length=25, choices=[(
#         'active', 'Active'), ('inactive', 'Inactive'), ('disabled', 'Disabled')], default='active')

#     def __str__(self):
#         return self.name


class TestTypeQuestionSet(models.Model):
    test_type = models.ForeignKey(TestType, on_delete=models.CASCADE)
    question_set = models.ForeignKey(
        QuestionSet, on_delete=models.CASCADE, null=True, blank=True)
    assist_question_set = models.ForeignKey(
        ASSISTQuestionSet, on_delete=models.CASCADE, null=True, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def clean(self):
        if not (bool(self.question_set) ^ bool(self.assist_question_set)):
            raise ValidationError(
                'Either a QuestionSet or an ASSISTQuestionSet must be set, but not both.')
