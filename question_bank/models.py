from django.db import models

# Model for Question Sets
class QuestionSet(models.Model):
    STATUS_CHOICES = (
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
        ('Disabled', 'Disabled'),
    )
    name = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')

    def __str__(self):
        return self.name

# Model for Questions
class Question(models.Model):
    ANSWER_TYPES = (
        ('boolean', 'Yes/No (boolean)'),
        ('radio', 'Not At All/../../Nearly Everyday (Radio)'),
        ('text', 'Open text field'),
    )
    question_set = models.ForeignKey(QuestionSet, on_delete=models.CASCADE)
    question_text = models.TextField()
    answer_type = models.CharField(max_length=20, choices=ANSWER_TYPES)
    icon = models.ImageField(upload_to='question_icons/', blank=True, null=True)

    def __str__(self):
        return self.question_text[:50]

# Model for Test Types
class TestType(models.Model):
    STATUS_CHOICES = (
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
        ('Disabled', 'Disabled'),
    )
    name = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    question_sets = models.ManyToManyField(QuestionSet, through='TestTypeQuestionSet')

    def __str__(self):
        return self.name

# Model to associate TestType with QuestionSet and maintain sequence
class TestTypeQuestionSet(models.Model):
    test_type = models.ForeignKey(TestType, on_delete=models.CASCADE)
    question_set = models.ForeignKey(QuestionSet, on_delete=models.CASCADE)
    sequence = models.PositiveIntegerField()

    class Meta:
        unique_together = ('test_type', 'question_set')

# Model for Substances in ASSIST question set
class Substance(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

# Model for Answers in ASSIST question set
class Answer(models.Model):
    SUBSTANCE_CHOICES = (
        ('Alcohol', 'Alcohol'),
        ('Tobacco', 'Tobacco'),
        ('Cannabis', 'Cannabis'),
        ('Other', 'Other'),
    )
    QUESTION_TYPES = (
        ('boolean', 'Yes/No (boolean)'),
        ('radio', 'Not At All/../../Nearly Everyday (Radio)'),
        ('text', 'Open text field'),
    )
    question = models.ForeignKey(Question, related_name='answers', on_delete=models.CASCADE)
    substance = models.ForeignKey(Substance, on_delete=models.CASCADE, null=True, blank=True)
    other_substance = models.CharField(max_length=100, blank=True, null=True)
    age_group = models.CharField(max_length=10)
    answer_type = models.CharField(max_length=20, choices=QUESTION_TYPES)
    answer_text = models.TextField()
    score = models.IntegerField()

    def __str__(self):
        return self.answer_text[:50]
