from django.db import models
from django.db.models.signals import post_save, pre_save, m2m_changed
from django.dispatch import receiver
from django.core.exceptions import ValidationError


class QuestionSet(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('disabled', 'Disabled'),
    ]
    
    name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=25, choices=STATUS_CHOICES, default='active')
    is_gyalsung = models.BooleanField(
        default=False, 
        help_text="Check if the question set is exclusively for Gyalsung users")

    def __str__(self):
        return self.name


class TestType(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('disabled', 'Disabled'),
    ]
    
    TEST_FOR_CHOICES = [
        ('HWSS', 'HWSS'),
        ('Gyalsung', 'Gyalsung'),
    ]
    
    name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=25, choices=STATUS_CHOICES, default='active')
    test_for = models.CharField(
        max_length=25, choices=TEST_FOR_CHOICES, default='HWSS',
        help_text="Specify whether this test type is for HWSS or Gyalsung")
    question_sets = models.ManyToManyField(
        'QuestionSet', through='TestTypeQuestionSet', related_name='test_types')

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        # Validation: test type should only have matching question sets
        if self.pk:
            # Check if any question set doesn't match the test type's requirements
            for question_set in self.question_sets.all():
                if self.test_for == 'Gyalsung' and not question_set.is_gyalsung:
                    raise ValidationError(
                        f"Gyalsung test type '{self.name}' can only have "
                        f"question sets that are marked as Gyalsung exclusive. "
                        f"'{question_set.name}' is not marked for Gyalsung."
                    )
                elif self.test_for == 'HWSS' and question_set.is_gyalsung:
                    raise ValidationError(
                        f"HWSS test type '{self.name}' cannot have "
                        f"question sets that are marked as Gyalsung exclusive. "
                        f"'{question_set.name}' is marked for Gyalsung."
                    )
    
    def is_gyalsung_exclusive(self):
        """Check if this test type is exclusively for Gyalsung users"""
        return self.test_for == 'Gyalsung'
    
    def can_user_access(self, is_user_gyalsung=False):
        """
        Check if a user can access this test type based on their Gyalsung status
        
        Access Rules:
        - Non-Gyalsung users: Can access ONLY HWSS test types
        - Gyalsung users: Can access ALL test types (both HWSS and Gyalsung)
        """
        if is_user_gyalsung:
            # Gyalsung users can access ALL test types
            return True
        else:
            # Non-Gyalsung users can ONLY access HWSS test types
            return self.test_for == 'HWSS'


class Substance(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]

    name = models.CharField(max_length=100, unique=True)
    status = models.CharField(
        max_length=25, choices=STATUS_CHOICES, default='active'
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

    def clean(self):
        super().clean()
        # Validate that test_type and question_set have matching requirements
        if self.test_type and self.question_set:
            if self.test_type.test_for == 'Gyalsung' and not self.question_set.is_gyalsung:
                raise ValidationError(
                    f"Gyalsung test type '{self.test_type.name}' can only have "
                    f"question sets that are marked as Gyalsung exclusive. "
                    f"'{self.question_set.name}' is not marked for Gyalsung."
                )
            elif self.test_type.test_for == 'HWSS' and self.question_set.is_gyalsung:
                raise ValidationError(
                    f"HWSS test type '{self.test_type.name}' cannot have "
                    f"question sets that are marked as Gyalsung exclusive. "
                    f"'{self.question_set.name}' is marked for Gyalsung."
                )


# SIGNALS - Defined after all models are defined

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


@receiver(pre_save, sender=TestTypeQuestionSet)
def validate_testtype_questionset(sender, instance, **kwargs):
    """
    Validate that test_type and question_set have matching requirements
    """
    if instance.test_type and instance.question_set:
        if instance.test_type.test_for == 'Gyalsung' and not instance.question_set.is_gyalsung:
            raise ValidationError(
                f"Gyalsung test type '{instance.test_type.name}' can only have "
                f"question sets that are marked as Gyalsung exclusive. "
                f"'{instance.question_set.name}' is not marked for Gyalsung."
            )
        elif instance.test_type.test_for == 'HWSS' and instance.question_set.is_gyalsung:
            raise ValidationError(
                f"HWSS test type '{instance.test_type.name}' cannot have "
                f"question sets that are marked as Gyalsung exclusive. "
                f"'{instance.question_set.name}' is marked for Gyalsung."
            )


@receiver(m2m_changed, sender=TestType.question_sets.through)
def validate_testtype_question_sets(sender, instance, action, **kwargs):
    """
    Validate ManyToMany changes for question_sets - matching validation
    """
    if action in ['pre_add']:
        # Check if any of the question sets being added have mismatched requirements
        question_sets = QuestionSet.objects.filter(pk__in=kwargs['pk_set'])
        
        if instance.test_for == 'Gyalsung':
            mismatched_question_sets = question_sets.filter(is_gyalsung=False)
            if mismatched_question_sets.exists():
                mismatched_names = ', '.join([qs.name for qs in mismatched_question_sets])
                raise ValidationError(
                    f"Gyalsung test type '{instance.name}' can only have "
                    f"question sets that are marked as Gyalsung exclusive. "
                    f"Attempting to add non-Gyalsung question sets: {mismatched_names}"
                )
        elif instance.test_for == 'HWSS':
            mismatched_question_sets = question_sets.filter(is_gyalsung=True)
            if mismatched_question_sets.exists():
                mismatched_names = ', '.join([qs.name for qs in mismatched_question_sets])
                raise ValidationError(
                    f"HWSS test type '{instance.name}' cannot have "
                    f"question sets that are marked as Gyalsung exclusive. "
                    f"Attempting to add Gyalsung-only question sets: {mismatched_names}"
                )