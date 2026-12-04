import unittest

from exercise_names import russian_exercise_name, words


class ExerciseNameTests(unittest.TestCase):
    def test_composes_equipment_and_movement(self):
        self.assertEqual(russian_exercise_name("Seated Cable Row"), "Тяга к корпусу на блоке сидя")
        self.assertEqual(russian_exercise_name("Barbell Bench Press"), "Жим лёжа со штангой")
        self.assertEqual(russian_exercise_name("One-Arm Single-Leg Dumbbell Romanian Deadlift"),
                         "Румынская тяга с гантелями на одной ноге одной рукой")

    def test_keeps_specific_variants_distinct(self):
        self.assertEqual(russian_exercise_name("Lat Pulldown"), "Тяга верхнего блока")
        self.assertEqual(russian_exercise_name("Behind-the-Neck Lat Pulldown"), "Тяга верхнего блока за голову")
        self.assertEqual(russian_exercise_name("Single Leg Press"), "Жим одной ногой")

    def test_normalizes_russian_and_punctuation(self):
        self.assertEqual(words("ЖИМ   лёжа (EZ-гриф)"), "жим лежа ez гриф")


if __name__ == "__main__":
    unittest.main()
