import unittest

from plan_rules import catalog_for, incompatibility


class PlanRulesTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {
            "cable-row": {"name_en": "Seated cable row", "equipment": "cable"},
            "overhead-press": {"name_en": "Dumbbell overhead press", "equipment": "dumbbell"},
            "barbell-squat": {"name_en": "Barbell back squat", "equipment": "barbell"},
            "leg-curl": {"name_en": "Lying leg curl", "equipment": "machine"},
            "push-up": {"name_en": "Push-up", "equipment": "bodyweight"},
        }

    def test_allowed_equipment_is_independent_of_model_selection(self):
        allowed = catalog_for({"equipment": "Блочный тренажёр; штанги нет"}, self.catalog)
        self.assertEqual(set(allowed), {"cable-row", "push-up"})

    def test_explicit_movement_limitation_filters_catalog_choice(self):
        profile = {"equipment": "гантели и штанга", "limits": "Без жима над головой и осевой нагрузки"}
        self.assertEqual(set(catalog_for(profile, self.catalog)), {"push-up"})

    def test_specific_machine_does_not_authorize_unrelated_machines(self):
        profile = {"gym": {"equipment": ["Тренажёр жима груди"]}, "equipment": "Все тренажёры"}
        self.assertTrue(incompatibility(profile, self.catalog["leg-curl"]))

    def test_explicit_name_is_checked_against_saved_translation(self):
        exercise = {"id": "cable-row", "name": "Тяга блока сидя", "equipment_code": "cable"}
        self.assertTrue(incompatibility(
            {"equipment": "блок", "exercise_exclusions": "тяга блока сидя"}, exercise
        ))


if __name__ == "__main__":
    unittest.main()
