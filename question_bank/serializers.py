from rest_framework import serializers
from .models import ASSISTAnswerOption, ASSISTQuestion, AgeSpecificScoring, TestType, QuestionSet, Question, AnswerOption, TestTypeQuestionSet, ASSISTQuestionSet


class AnswerOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnswerOption
        fields = '__all__'


class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerOptionSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = '__all__'


class QuestionSetSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = QuestionSet
        fields = '__all__'


class TestTypeSerializer(serializers.ModelSerializer):
    question_sets = QuestionSetSerializer(many=True, read_only=True)

    class Meta:
        model = TestType
        # Explicitly specify the fields if '__all__' doesn't fetch nested relationships
        fields = ['id', 'name', 'status', 'question_sets']


class AgeSpecificScoringSerializer(serializers.ModelSerializer):
    age_group_name = serializers.CharField(
        source='age_group.name', read_only=True)

    class Meta:
        model = AgeSpecificScoring
        fields = ('score', 'age_group_name')


class ASSISTAnswerOptionSerializer(serializers.ModelSerializer):
    substance_name = serializers.CharField(source='substance.name', read_only=True)
    age_scores = AgeSpecificScoringSerializer(many=True, read_only=True)

    class Meta:
        model = ASSISTAnswerOption
        fields = '__all__'


class ASSISTQuestionSerializer(serializers.ModelSerializer):
    answers = ASSISTAnswerOptionSerializer(
        many=True, read_only=True)

    class Meta:
        model = ASSISTQuestion
        fields = '__all__'


class ASSISTQuestionSetSerializer(serializers.ModelSerializer):
    assist_questions = ASSISTQuestionSerializer(many=True, read_only=True)

    class Meta:
        model = ASSISTQuestionSet
        fields = '__all__'


class TestTypeQuestionSetSerializer(serializers.ModelSerializer):
    question_set = QuestionSetSerializer(read_only=True)
    assist_question_set = ASSISTQuestionSetSerializer(read_only=True)

    class Meta:
        model = TestTypeQuestionSet
        fields = '__all__'


class TestTypeSerializer(serializers.ModelSerializer):
    question_sets_details = serializers.SerializerMethodField()

    class Meta:
        model = TestType
        fields = ['id', 'name', 'status', 'question_sets_details']

    def get_question_sets_details(self, obj):
        test_type_question_sets = TestTypeQuestionSet.objects.filter(test_type=obj).prefetch_related(
            'question_set__questions__answers', 'assist_question_set__assist_questions__answers__age_scores').order_by('order')
        serializer = TestTypeQuestionSetSerializer(
            instance=test_type_question_sets, many=True)
        return serializer.data
