from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import ASSISTAnswerOption, ASSISTQuestion, ASSISTQuestionSet, AgeGroup, AgeSpecificScoring, QuestionSet, Question, AnswerOption, Substance, TestType, TestTypeQuestionSet


class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 0
    fields = ['option', 'points']


class TestTypeQuestionSetInline(admin.TabularInline):
    model = TestTypeQuestionSet
    extra = 1
    fields = ['question_set', 'assist_question_set', 'order']


def edit_link(obj):
    if obj.id:
        url = reverse('admin:%s_%s_change' % (
            obj._meta.app_label, obj._meta.model_name), args=[obj.id])
        button_html = '<a href="{}" style="display: inline-block; padding: 6px 12px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px;">Edit</a>'.format(
            url)
        return format_html(button_html)
    return ''


@admin.register(QuestionSet)
class QuestionSetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status', 'edit_link')
    list_filter = ('status',)
    search_fields = ('name',)

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'question_set', 'answer_type', 'edit_link')
    list_filter = ('question_set', 'answer_type')
    search_fields = ('text',)
    inlines = [AnswerOptionInline,]

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'

    def get_inline_instances(self, request, obj=None):
        if obj is None or obj.answer_type == 'open_ended':
            return []
        return super().get_inline_instances(request, obj)


@admin.register(TestType)
class TestTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status', 'edit_link')
    list_filter = ('status',)
    search_fields = ('name',)
    inlines = (TestTypeQuestionSetInline,)

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'

    fieldsets = (
        (None, {
            'fields': ('name', 'status')
        }),
        ('Advanced options', {
            'classes': ('collapse',),
            'fields': (),
        }),
    )


class AgeSpecificScoringInline(admin.TabularInline):
    model = AgeSpecificScoring
    extra = 0


class ASSISTAnswerOptionInline(admin.TabularInline):
    model = ASSISTAnswerOption
    extra = 0
    inlines = [AgeSpecificScoringInline]


@admin.register(Substance)
class SubstanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'edit_link')
    search_fields = ('name',)

    def edit_link(self, obj):
        if obj.id:
            url = reverse('admin:%s_%s_change' % (
                obj._meta.app_label, obj._meta.model_name), args=[obj.id])
            return format_html('<a href="{}">Edit</a>', url)
        return ''
    edit_link.short_description = 'Edit'


@admin.register(ASSISTQuestionSet)
class ASSISTQuestionSetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status', 'edit_link')
    search_fields = ('name',)

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'


@admin.register(ASSISTQuestion)
class ASSISTQuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'question_set', 'edit_link')
    list_filter = ('question_set',)
    search_fields = ('text',)
    inlines = [ASSISTAnswerOptionInline]

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'


@admin.register(AgeGroup)
class AgeGroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'edit_link')
    search_fields = ('name',)

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'


@admin.register(AgeSpecificScoring)
class AgeSpecificScoringAdmin(admin.ModelAdmin):
    list_display = ('id', 'answer_option', 'age_group', 'score', 'edit_link')
    list_filter = ('age_group', 'answer_option__substance')
    search_fields = ('age_group__name', 'answer_option__option')

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'


class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 0


class TestTypeQuestionSetInline(admin.TabularInline):
    model = TestTypeQuestionSet
    extra = 1
