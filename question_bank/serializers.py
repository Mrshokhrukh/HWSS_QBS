from rest_framework import serializers
from .models import Substance, TestType, QuestionSet, Question, AnswerOption, TestTypeQuestionSet, AgeGroup


class AnswerOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnswerOption
        fields = '__all__'


class SubstanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Substance
        fields = ['name']


class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerOptionSerializer(many=True, read_only=True)
    age_group_tags = serializers.SlugRelatedField(
        many=True, slug_field='name', read_only=True)
    # Use SerializerMethodField to customize the representation
    substances = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = ['id', 'text', 'question_set', 'answer_type',
                  'answers', 'icon', 'age_group_tags', 'substances']  # Remove the trailing comma here

    def get_substances(self, obj):
        # Return the substance names as a list of strings
        return [substance.name for substance in obj.substances.all()]


class QuestionSetSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = QuestionSet
        fields = '__all__'


class TestTypeSerializer(serializers.ModelSerializer):
    question_sets = serializers.SerializerMethodField()

    def get_question_sets(self, obj):
        question_sets = obj.question_sets.prefetch_related(
            'questions__answers').all()
        return QuestionSetSerializer(question_sets, many=True).data

    class Meta:
        model = TestType
        fields = ['id', 'name', 'status', 'question_sets']


class AgeGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgeGroup
        fields = ['id', 'name']


class TestTypeQuestionSetSerializer(serializers.ModelSerializer):
    question_set = QuestionSetSerializer(read_only=True)

    class Meta:
        model = TestTypeQuestionSet
        fields = ['test_type', 'question_set', 'order']
