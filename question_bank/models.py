from django.db import models

class QuestionSet(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('disabled', 'Disabled'),
    ]
    name = models.CharField(max_length=100)
    status = models.CharField(max_length=8, choices=STATUS_CHOICES, default='active')

    def __str__(self):
        return self.name

class Question(models.Model):
    ANSWER_TYPE_CHOICES = [
        ('boolean', 'Yes/No'),
        ('radio', 'Not At All/.../Nearly Everyday'),
        ('text', 'Open Text Field'),
    ]
    question_set = models.ForeignKey(QuestionSet, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    answer_type = models.CharField(max_length=10, choices=ANSWER_TYPE_CHOICES)
    icon = models.ImageField(upload_to='question_icons/', null=True, blank=True)

    def __str__(self):
        return self.text

class AnswerOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    option = models.CharField(max_length=255)
    points = models.IntegerField()

    def __str__(self):
        return f"{self.option} ({self.points} points)"

class TestType(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('disabled', 'Disabled'),
    ]
    name = models.CharField(max_length=100)
    status = models.CharField(max_length=8, choices=STATUS_CHOICES, default='active')
    question_sets = models.ManyToManyField(QuestionSet, related_name='test_types')

    def __str__(self):
        return self.name

class Substance(models.Model):
    name = models.CharField(max_length=255)
    question_set = models.ForeignKey(QuestionSet, on_delete=models.CASCADE, related_name='substances')

    def __str__(self):
        return self.name

class SubstanceAnswerOption(AnswerOption):
    AGE_GROUP_CHOICES = [
        ('14_and_below', '14 and Below'),
        ('15_to_17', '15 to 17'),
        ('18_and_above', '18 and Above'),
    ]
    substance = models.ForeignKey(Substance, on_delete=models.CASCADE, related_name='answers')
    age_group = models.CharField(max_length=12, choices=AGE_GROUP_CHOICES)

    def __str__(self):
        return f"{self.substance.name} - {self.option} ({self.age_group})"
