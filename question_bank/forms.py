from django.forms.models import BaseInlineFormSet
from django.core.exceptions import ValidationError


class TestTypeQuestionSetInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        test_type = self.instance
        if test_type.test_for == 'HWSS':
            gyalsung_sets = []

            for form in self.forms:
                if not form.cleaned_data or form.cleaned_data.get('DELETE', False):
                    continue

                question_set = form.cleaned_data.get('question_set')
                if question_set and question_set.is_gyalsung:
                    gyalsung_sets.append(question_set.name)

            if gyalsung_sets:
                raise ValidationError(
                    f"Cannot assign Gyalsung-only question sets to HWSS test type. "
                    f"Invalid sets: {', '.join(gyalsung_sets)}"
                )
