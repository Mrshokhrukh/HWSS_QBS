from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import post_save
from django.db.models.signals import m2m_changed
from django.dispatch import receiver

from question_bank.constants import QUESTIONS_STATUS_CHOICES, SUBSTANCE_STATUS_CHOICES, TEST_FOR_CHOICES


class QuestionSet(models.Model):
    name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=25, choices=QUESTIONS_STATUS_CHOICES, default='active')
    is_gyalsung = models.BooleanField(
        default=False, 
        help_text="Check if the question set is exclusively for Gyalsung users")

    def __str__(self):
        return self.name


class TestType(models.Model):
    name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=25, choices=QUESTIONS_STATUS_CHOICES, default='active')
    test_for = models.CharField(
        max_length=25, choices=TEST_FOR_CHOICES, default='HWSS',
        help_text="Specify whether this test type is for HWSS or Gyalsung")
    question_sets = models.ManyToManyField(
        'QuestionSet', through='TestTypeQuestionSet', related_name='test_types')

    def __str__(self):
        return self.name
    
    def clean(self):
        if self.pk and self.test_for == 'HWSS':
            invalid_qsets = self.question_sets.filter(is_gyalsung=True)
            if invalid_qsets.exists():
                names = ', '.join(invalid_qsets.values_list('name', flat=True))
                raise ValidationError({
                    'question_sets': (
                        f"Cannot assign Gyalsung-only question sets to HWSS test type. "
                        f"Invalid sets: {names}"
                    )
                })

    def save(self, *args, **kwargs):
        self.full_clean()  # Ensure clean() is called
        super().save(*args, **kwargs)


class Substance(models.Model):
    name = models.CharField(max_length=100, unique=True)
    status = models.CharField(
        max_length=25, choices=SUBSTANCE_STATUS_CHOICES, default='active'
    )
    answered = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class AgeGroup(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class AnswerType(models.Model):
    name = models.CharField(max_length=25, unique=True)
    use_text_field = models.BooleanField(
        default=False, help_text="Check this if the answer type uses a text field for open-ended answers.")

    def __str__(self):
        return self.name


class Question(models.Model):
    question_set = models.ForeignKey(
        QuestionSet, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    answer_type = models.ForeignKey(
        AnswerType, on_delete=models.SET_NULL, null=True, blank=True, related_name='questions')
    icon = models.ImageField(
        upload_to='question_icons/', null=True, blank=True)
    age_group_tags = models.ManyToManyField(AgeGroup, blank=True)
    substances = models.ManyToManyField(
        Substance, blank=True, related_name='questions')

    def __str__(self):
        return self.text


class AnswerOption(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name='answers')
    option = models.CharField(max_length=255)
    points = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.option} ({'N/A' if self.points is None else str(self.points) + ' points'})"


class PreConfiguredAnswer(models.Model):
    answer_type = models.ForeignKey(
        AnswerType, on_delete=models.CASCADE, related_name='preconfigured_answers')
    option = models.CharField(max_length=255)
    default_score = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.option} (Default score: {self.default_score if self.default_score is not None else 'N/A'})"


class TestTypeQuestionSet(models.Model):
    test_type = models.ForeignKey(TestType, on_delete=models.CASCADE)
    question_set = models.ForeignKey(
        QuestionSet, on_delete=models.CASCADE, null=True, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']


@receiver(post_save, sender=Question)
def create_answer_options(sender, instance, created, **kwargs):
    if created and instance.answer_type and not instance.answer_type.use_text_field:
        pre_configured_answers = instance.answer_type.preconfigured_answers.all()
        for pre_configured_answer in pre_configured_answers:
            AnswerOption.objects.create(
                question=instance,
                option=pre_configured_answer.option,
                points=pre_configured_answer.default_score
            )
