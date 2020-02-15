from rest_framework import serializers
# from .models import QuestionSet, Question, AnswerOption, TestType, Substance, SubstanceAnswerOption

# class AnswerOptionSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = AnswerOption
#         fields = ['option', 'points']

# class SubstanceAnswerOptionSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = SubstanceAnswerOption
#         fields = ['option', 'points', 'age_group']

# class QuestionSerializer(serializers.ModelSerializer):
#     answers = AnswerOptionSerializer(many=True, read_only=True)

#     class Meta:
#         model = Question
#         fields = ['id', 'text', 'answer_type', 'icon', 'answers']

# class SubstanceSerializer(serializers.ModelSerializer):
#     answers = SubstanceAnswerOptionSerializer(many=True, source='substanceansweroption_set')

#     class Meta:
#         model = Substance
#         fields = ['name', 'answers']

# class QuestionSetSerializer(serializers.ModelSerializer):
#     questions = QuestionSerializer(many=True, read_only=True)
#     substances = SubstanceSerializer(many=True, read_only=True)

#     class Meta:
#         model = QuestionSet
#         fields = ['id', 'name', 'status', 'questions', 'substances']

# class TestTypeSerializer(serializers.ModelSerializer):
#     question_sets = QuestionSetSerializer(many=True, read_only=True)

#     class Meta:
#         model = TestType
#         fields = ['id', 'name', 'status', 'question_sets']
