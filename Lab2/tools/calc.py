# -*- coding: utf-8 -*-
"""Расчёты по требованиям: оценки, рейтинг, покрытие."""

import re

from lab2_data import REQUIREMENTS, WEIGHTS, SR_UC, SR_F, TEST_CASES, STAKEHOLDERS

# Пересмотр оценки NFR-04 по итогам ролевой валидации (раздел 11 реестра).
REVISIONS = {
    "NFR-04": dict(
        scores=(4, 4, 3, 5, 1),
        old=2.15,
        reason="Созвоны 40–60 минут являются типовыми для целевых пользователей; "
               "обработка длинного транскрипта реализуется чанкингом без замены модели, "
               "поэтому стоимость и риск пересмотрены.",
    ),
}


def wsum(scores):
    return round(
        scores[0] * WEIGHTS["bv"]
        + scores[1] * WEIGHTS["cost"]
        + scores[2] * WEIGHTS["risk"]
        + scores[3] * WEIGHTS["stk"]
        + scores[4] * WEIGHTS["reg"],
        2,
    )


def effective(req):
    rev = REVISIONS.get(req["id"])
    return rev["scores"] if rev else req["score"]


def scored():
    """Все требования, кроме Won't Have, с итоговой оценкой."""
    out = []
    for r in REQUIREMENTS:
        if r["score"] is None:
            continue
        s = effective(r)
        out.append((r, s, wsum(s)))
    return out


def ranked():
    rows = sorted(scored(), key=lambda x: (-x[2], -x[1][4], -x[1][0], x[0]["id"]))
    result = []
    prev = None
    rank = 0
    for i, (r, s, k) in enumerate(rows, 1):
        if prev is None or abs(k - prev) > 1e-9:
            rank = i
            prev = k
        result.append((rank, r, s, k))
    return result


def must_stats():
    total = len(REQUIREMENTS)
    must = sum(1 for r in REQUIREMENTS if r["moscow"] == "Must Have")
    should = sum(1 for r in REQUIREMENTS if r["moscow"] == "Should Have")
    wont = sum(1 for r in REQUIREMENTS if r["moscow"] == "Won't Have")
    return total, must, should, wont, round(must * 100.0 / total, 1)


def type_counts():
    d = {}
    for r in REQUIREMENTS:
        d[r["type"]] = d.get(r["type"], 0) + 1
    return d


def sr_stakeholders(req, all_stakeholders=True):
    ids = set(re.findall(r"StH-(\d\d)", req["source"]))
    return {f"StH-{i}" for i in ids}


def stakeholder_coverage():
    cov = {sid: [] for sid, _, _ in STAKEHOLDERS}
    for r in REQUIREMENTS:
        for sid in sr_stakeholders(r):
            cov[sid].append(r["id"])
    return cov


def external_source(req):
    s = req["source"]
    s = re.sub(r"StH-\d\d(,\s*StH-\d\d)*", "", s)
    s = re.sub(r"UC-\d\d", "", s)
    s = s.replace(";", "").replace("  ", " ").strip(" ,;")
    return s if s else "—"


def sr_with_uc():
    return sum(1 for r in REQUIREMENTS if SR_UC.get(r["id"]))


def sr_with_func():
    return sum(1 for r in REQUIREMENTS if SR_F.get(r["id"]))


def sr_with_tc():
    tc_reqs = {t[1] for t in TEST_CASES}
    return sum(1 for r in REQUIREMENTS if r["id"] in tc_reqs)


def orphan_sr():
    """Требования без сценария, функции или тест-кейса."""
    tc_reqs = {t[1] for t in TEST_CASES}
    return [r["id"] for r in REQUIREMENTS
            if not SR_UC.get(r["id"]) or not SR_F.get(r["id"]) or r["id"] not in tc_reqs]


def fmt(x):
    return f"{x:.2f}".replace(".", ",")
