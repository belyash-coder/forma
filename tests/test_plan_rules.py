import unittest

from plan_rules import catalog_for, existing_plan_issue, incompatibility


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

    def test_existing_plan_can_contain_unconfirmed_equipment(self):
        exercise = {"name": "Жим груди", "equipment_code": "machine"}
        issue = existing_plan_issue({}, exercise)
        self.assertEqual(issue[:2], ("unconfirmed_equipment", False))

    def test_existing_plan_still_flags_explicit_absence(self):
        exercise = {"name": "Разведение рук", "equipment_code": "resistance_band"}
        issue = existing_plan_issue({"gym": {"notes": "Нет резиновой ленты"}}, exercise)
        self.assertEqual(issue[:2], ("missing_equipment", True))

    def test_small_gym_addition_does_not_remove_known_cable_equipment(self):
        profile = {"equipment": "Блочный тренажёр", "gym": {"equipment": ["Гантели"]}}
        self.assertIsNone(existing_plan_issue(profile, self.catalog["cable-row"]))


if __name__ == "__main__":
    unittest.main()
