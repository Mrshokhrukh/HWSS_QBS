from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django import forms
from .models import (
    QuestionSet, Question, AnswerOption, Substance, TestType, 
    TestTypeQuestionSet, AgeGroup, AnswerType, PreConfiguredAnswer
)


def edit_link(obj):
    if obj.id:
        url = reverse('admin:%s_%s_change' % (
            obj._meta.app_label, obj._meta.model_name), args=[obj.id])
        button_html = '<a href="{}" style="display: inline-block; padding: 6px 12px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px;">Edit</a>'.format(
            url)
        return format_html(button_html)
    return ''


class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 0
    fields = ['option', 'points']
    can_delete = True
    show_change_link = True


class TestTypeQuestionSetInline(admin.TabularInline):
    model = TestTypeQuestionSet
    extra = 1
    fields = ['question_set', 'order']
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "question_set":
            # Get the parent TestType instance
            if request.resolver_match.kwargs.get('object_id'):
                try:
                    test_type = TestType.objects.get(pk=request.resolver_match.kwargs['object_id'])
                    # Filter question sets to only show those matching the test type's test_for
                    kwargs["queryset"] = QuestionSet.objects.filter(test_for=test_type.test_for)
                except TestType.DoesNotExist:
                    pass
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(QuestionSet)
class QuestionSetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status', 'test_for', 'is_gyalsung', 'edit_link')
    list_filter = ('status', 'test_for', 'is_gyalsung')
    search_fields = ('name',)
    fields = ('name', 'status', 'test_for', 'is_gyalsung')
    
    def save_model(self, request, obj, form, change):
        # Sync test_for with is_gyalsung when saving
        if obj.is_gyalsung:
            obj.test_for = 'Gyalsung'
        else:
            obj.test_for = 'HWSS'
        super().save_model(request, obj, form, change)

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'question_set', 'get_question_set_test_for', 'get_answer_type', 'edit_link')
    list_filter = ('question_set__test_for', 'question_set', 'answer_type__name')
    search_fields = ('text',)
    inlines = [AnswerOptionInline,]
    filter_horizontal = ('substances', 'age_group_tags')

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'

    def get_answer_type(self, obj):
        return obj.answer_type.name if obj.answer_type else '-'
    get_answer_type.admin_order_field = 'answer_type__name'
    get_answer_type.short_description = 'Answer Type'
    
    def get_question_set_test_for(self, obj):
        return obj.question_set.test_for if obj.question_set else '-'
    get_question_set_test_for.admin_order_field = 'question_set__test_for'
    get_question_set_test_for.short_description = 'Test For'


@admin.register(TestType)
class TestTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status', 'test_for', 'edit_link')
    list_filter = ('status', 'test_for')
    search_fields = ('name',)
    inlines = (TestTypeQuestionSetInline,)
    fields = ('name', 'status', 'test_for')

    def edit_link(self, obj):
        return edit_link(obj)
    edit_link.short_description = 'Edit'


@admin.register(Substance)
class SubstanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status', 'answered', 'edit_link')
    list_filter = ('status', 'answered')
    search_fields = ('name',)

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


class PreConfiguredAnswerInline(admin.TabularInline):
    model = PreConfiguredAnswer
    extra = 1
    fields = ['option', 'default_score']


@admin.register(AnswerType)
class AnswerTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'use_text_field')
    list_filter = ('use_text_field',)
    search_fields = ('name',)
    inlines = [PreConfiguredAnswerInline]