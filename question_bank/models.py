from django.db import models

class QuestionSet(models.Model):
    name = models.CharField(max_length=255)
    status = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class QuestionType(models.Model):
    name = models.CharField(max_length=100) 
    description = models.TextField()

    def __str__(self):
        return self.name

class Question(models.Model):
    question_set = models.ForeignKey(QuestionSet, related_name='questions', on_delete=models.CASCADE)
    question_text = models.TextField()
    question_type = models.ForeignKey(QuestionType, related_name='questions', on_delete=models.CASCADE)
    icon = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.question_text

class AnswerOption(models.Model):
    question = models.ForeignKey(Question, related_name='answers', on_delete=models.CASCADE)
    option_text = models.CharField(max_length=255)


    def __str__(self):
        return self.option_text

class Substance(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

class AgeGroup(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class ResponseOption(models.Model):
    answer_option = models.ForeignKey(AnswerOption, related_name='response_options', on_delete=models.CASCADE)
    age_group = models.ForeignKey(AgeGroup, related_name='response_options', on_delete=models.CASCADE)
    score = models.IntegerField()


    def __str__(self):
        return f"{self.answer_option} - {self.age_group}: {self.score} points"
