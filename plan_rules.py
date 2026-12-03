"""Deterministic catalog rules for equipment and user-selected exclusions."""
import re

EQUIPMENT = {
    "bodyweight": r"body[ _-]?weight|собственн\w* вес|без (?:инвентаря|оборудования|отягощения)|коврик",
    "barbell": r"barbell|\bez\b|штанг|гриф",
    "dumbbell": r"dumbbell|гантел",
    "cable": r"cable|блок|блоч|кроссовер",
    "machine": r"\bmachines?\b|тренаж[её]р\w*",
    "chest_press_machine": r"chest press|жим(?:а|е)? груди",
    "lat_pulldown_machine": r"lat pulldown|верхн\w* блок",
    "row_machine": r"row machine|машинн\w* тяг|тренажер\w* (?:для )?тяг",
    "leg_curl_machine": r"leg curl|сгибан\w* ног",
    "bench": r"\bbench\b|скамь",
    "kettlebell": r"kettlebell|гир[яеиюь]",
    "resistance_band": r"resistance band|резин|эспандер|эластичн|лента|лент[ыуе]",
    "pull_up_bar": r"pull up bar|турник",
    "dip_machine": r"dip machine|брусь",
    "smith_machine": r"smith|смит",
    "leg_press_machine": r"leg press|жим ног",
    "assisted_pullup_machine": r"assisted pullup|гравитрон",
    "ab_wheel": r"ab wheel|ролик",
    "treadmill": r"treadmill|дорожк",
    "elliptical": r"elliptical|эллипс",
    "air_bike": r"air bike|аэробайк|велотренаж",
}

MOVEMENTS = {
    "overhead": (
        r"жим\w*[^.;]{0,30}(?:над голов|вверх|вертикаль)|overhead press|жима? стоя",
        r"overhead press|military press|shoulder press|arnold press|push press|press overhead|handstand push|behind the neck press",
    ),
    "spinal_loading": (
        r"осев\w* нагруз|spinal load",
        r"back squat|front squat|barbell squat|barbell lunge|smith.*squat|deadlift|good morning|overhead press|military press|push press|barbell row|zercher",
    ),
    "squat": (r"присед|\bsquats?\b", r"\bsquats?\b"),
    "deadlift": (r"станов\w* тяг|\bdeadlifts?\b", r"\bdeadlifts?\b"),
    "jump": (r"прыж|\bjumps?\b", r"\bjump\w*\b|\bhop\w*\b|plyometric"),
}


def normalized(text):
    return re.sub(r"[^\w]+", " ", str(text or "").casefold().replace("ё", "е").replace("_", " ")).strip()


def equipment_codes(text, *, positive_only=False):
    found = set()
    for clause in re.split(r"[,;\n.!?•]|\bно\b", str(text or "").casefold().replace("_", " ")):
        if positive_only and re.search(r"\b(нет|недоступ\w*|отсутств\w*|нельзя|кроме|исключ\w*|without|except|unavailable|no)\b", clause):
            continue
        codes = {code for code, pattern in EQUIPMENT.items() if re.search(pattern, clause)}
        # A description of a specific machine does not grant access to all machines.
        if "machine" in codes and (codes - {"machine"}) and not re.fullmatch(r"\s*(machines?|тренаж[её]ры)\s*", clause):
            codes.remove("machine")
        found.update(codes)
    return found


def equipment_for(profile):
    gym = profile.get("gym")
    checked = gym.get("equipment") if isinstance(gym, dict) else None
    if isinstance(checked, list) and checked:
        notes = gym.get("notes") or ""
        availability = [*checked, notes]
    else:
        availability = [profile.get("equipment")]
    return {"bodyweight"} | set().union(*(equipment_codes(x, positive_only=True) for x in availability))


def equipment_required(exercise):
    raw = exercise.get("equipment_code") or exercise.get("equipment")
    name = normalized(exercise.get("name_en") or exercise.get("name") or exercise.get("id"))
    if not raw or normalized(raw) in ("bodyweight", "body weight", "none", "без оборудования"):
        return {"bodyweight"}
    if normalized(raw) == "machine":
        specific = equipment_codes(name) & {"leg_press_machine", "assisted_pullup_machine", "smith_machine", "dip_machine", "chest_press_machine", "lat_pulldown_machine", "row_machine", "leg_curl_machine"}
        return specific or {"machine"}
    return equipment_codes(raw) or {normalized(raw)}


def excluded_by_profile(profile, exercise):
    text = normalized(" ".join(str(exercise.get(key) or "") for key in ("id", "name_en", "name", "name_ru")))
    explicit = {normalized(x) for x in re.split(r"[\n;,]", str(profile.get("exercise_exclusions") or "")) if normalized(x)}
    if any(f" {term} " in f" {text} " for term in explicit):
        return True
    # Positive assertions in the dedicated limitations field describe exclusions;
    # remove common explicit declarations that a movement is allowed.
    limits = re.sub(r"[^.;\n,]*(?:можно|разрешен\w*|без ограничений|no restrictions)[^.;\n,]*", "", str(profile.get("limits") or "").casefold())
    return any(re.search(source, limits) and re.search(target, text) for source, target in MOVEMENTS.values())


def incompatibility(profile, exercise):
    if excluded_by_profile(profile, exercise):
        return "Упражнение совпадает с ограничением профиля."
    if not equipment_required(exercise) <= equipment_for(profile):
        return "Нужного оборудования нет в подтверждённом списке."
    return None


def existing_plan_issue(profile, exercise):
    """Treat incomplete inventory as a question for an already-approved plan."""
    if excluded_by_profile(profile, exercise):
        return "restriction", True, "Совпадает с ограничением профиля."
    needed = equipment_required(exercise)
    gym = profile.get("gym")
    notes = gym.get("notes") if isinstance(gym, dict) else ""
    inventory = [profile.get("equipment"), notes]
    negative = set()
    for value in inventory:
        clauses = re.split(r"[,;\n.!?•]|\bно\b", str(value or "").casefold())
        for clause in clauses:
            denial = re.search(r"\b(?:нет|недоступ\w*|отсутств\w*|кроме|without|except|unavailable|no)\b", clause)
            if denial:
                negative.update(equipment_codes(clause[denial.end():]))
    if (needed - {"bodyweight"}) & negative:
        return "missing_equipment", True, "В профиле указано, что этого оборудования нет."
    known = equipment_for(profile) | equipment_codes(profile.get("equipment"), positive_only=True)
    if not needed <= known:
        return "unconfirmed_equipment", False, "Оборудование не подтверждено в профиле."
    return None


def catalog_for(profile, catalog):
    return {slug: exercise for slug, exercise in catalog.items() if not incompatibility(profile, {**exercise, "id": slug})}
