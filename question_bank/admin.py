from django.contrib import admin
from .models import QuestionSet, Question, AnswerOption, TestType, Substance, SubstanceAnswerOption

class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 1

@admin.register(QuestionSet)
class QuestionSetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status')
    list_filter = ('status',)
    search_fields = ('name',)

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    inlines = [AnswerOptionInline,]
    list_display = ('id', 'text', 'question_set', 'answer_type')
    list_filter = ('question_set', 'answer_type')
    search_fields = ('text',)

@admin.register(TestType)
class TestTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status')
    list_filter = ('status',)
    search_fields = ('name',)
    filter_horizontal = ('question_sets',)

@admin.register(Substance)
class SubstanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)
    list_filter = ('question_set',)

@admin.register(SubstanceAnswerOption)
class SubstanceAnswerOptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'substance', 'option', 'points', 'age_group')
    list_filter = ('substance', 'age_group')
    search_fields = ('option',)
