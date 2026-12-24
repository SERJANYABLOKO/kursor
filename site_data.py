# -*- coding: utf-8 -*-
"""Единый источник данных о курсах и подписке КУРСОР."""

from site_data_a import COURSES as _A
from site_data_b import COURSES as _B
from site_data_c import DEMO_COURSE

BRAND = "КУРСОР"
BRAND_LATIN = "KURSOR"
SITE_URL = "https://serjanyabloko.github.io/kursor/"
REPO_URL = "https://github.com/SERJANYABLOKO/kursor"
GITHUB_USER = "SERJANYABLOKO"

SUBSCRIPTION = {
    "monthly": 799,
    "annual": 5990,
    "annual_per_month": 499,
    "annual_save": 3598,
    "annual_save_percent": 38,
}

CATEGORIES = ["Frontend", "Python", "Инструменты", "Продвижение", "AI"]

COURSES = _A + _B


def total_lessons(course):
    return sum(len(m["lessons"]) for m in course["modules"])


def enrich(courses=None):
    items = courses or COURSES
    for c in items:
        c["lessons_count"] = total_lessons(c)
        c["modules_count"] = len(c["modules"])
        c["lesson_list"] = [
            {"module": mi, "module_title": m["title"], "lesson": li, "index": mi * 3 + li,
             "title": l["t"], "desc": l["d"], "practice": l["p"], "code": m["code"]}
            for mi, m in enumerate(c["modules"])
            for li, l in enumerate(m["lessons"])
        ]
    return items


enrich()
enrich([DEMO_COURSE])
ALL_COURSES = [DEMO_COURSE] + COURSES

TOTAL_PRICE = sum(c["price"] for c in COURSES)
MIN_PRICE = min(c["price"] for c in COURSES)
MAX_PRICE = max(c["price"] for c in COURSES)
TOTAL_LESSONS = sum(c["lessons_count"] for c in COURSES)
COURSES_BY_SLUG = {c["slug"]: c for c in COURSES}
CATEGORY_COUNTS = {cat: sum(1 for c in COURSES if c["category"] == cat) for cat in CATEGORIES}

if __name__ == "__main__":
    print(BRAND, len(COURSES), "курсов", f"{MIN_PRICE}–{MAX_PRICE} ₽", "сумма", TOTAL_PRICE, "уроков", TOTAL_LESSONS)
    for c in COURSES:
        print(c["num"], c["slug"], c["price"], c["lessons_count"], c["hours"], len(c["modules"]))
