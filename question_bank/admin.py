from django.contrib import admin
from .models import QuestionSet, Question, TestType, Substance, Answer

# Inline admin for Answers to allow dynamic addition based on question type
class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 1

# Admin for QuestionSet
@admin.register(QuestionSet)
class QuestionSetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status')

# Admin for Questions with dynamic handling for ASSIST answers
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'question_text_short', 'question_set', 'answer_type')
    inlines = [AnswerInline]

    def question_text_short(self, obj):
        return obj.question_text[:50]

# Admin for TestType with a custom form to handle sequence of question sets
@admin.register(TestType)
class TestTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status')

# Admin for Substance, specific to ASSIST
@admin.register(Substance)
class SubstanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')

# Admin for Answers, showing details and allowing for scoring adjustments
@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('id', 'question', 'substance', 'age_group', 'answer_text_short', 'score')

    def answer_text_short(self, obj):
        return obj.answer_text[:50]
