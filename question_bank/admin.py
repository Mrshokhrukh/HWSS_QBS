from django.contrib import admin
from .models import QuestionSet, Question, AnswerOption, TestType, TestTypeQuestionSet, ASSISTQuestionSet, ASSISTQuestion, ASSISTAnswerOption

class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 0  # Adjusted to show no extra forms by default

@admin.register(QuestionSet)
class QuestionSetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status')
    list_filter = ('status',)
    search_fields = ('name',)

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'question_set', 'answer_type')
    list_filter = ('question_set', 'answer_type')
    search_fields = ('text',)
    inlines = [AnswerOptionInline,]

    def get_inline_instances(self, request, obj=None):
        if obj is None or obj.answer_type == 'open_ended':
            return []
        return super(QuestionAdmin, self).get_inline_instances(request, obj)

class TestTypeQuestionSetInline(admin.TabularInline):
    model = TestTypeQuestionSet
    extra = 1

@admin.register(TestType)
class TestTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status')
    list_filter = ('status',)
    search_fields = ('name',)
    inlines = (TestTypeQuestionSetInline,)



# Assuming direct management of ASSIST questions/options is needed
@admin.register(ASSISTQuestion)
class ASSISTQuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'question_set']
    # No direct creation/editing of question_set since it's predefined

@admin.register(ASSISTAnswerOption)
class ASSISTAnswerOptionAdmin(admin.ModelAdmin):
    list_display = ['question', 'option', 'points']
    list_filter = ['question']
    search_fields = ['option']