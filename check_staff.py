#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Толины тогтмолууд
REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # updated_at < 2024-09-01 бол хуучирсан

# "мэдээлэл байхгүй" — "ү"-г латин "v"/"y"-ээр андуурч бичсэн хувилбарыг ч барина
_NO_INFO = re.compile(r"^мэдээлэл\s+байхг[үvy]й$", re.IGNORECASE)
_EMAIL = re.compile(r"^[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}$")
_MULTI_EMAIL = re.compile(r"[,;\s]")
_STAFF_ID = re.compile(r"^S\d{5}$")
_PHONE = re.compile(r"^\d{4}$")
_ROOM = re.compile(r"^\d{3}[а-яёөү]?$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_LATIN = re.compile(r"[A-Za-z]")


def is_placeholder(value):
    """Толины "Дутуу утгын тухай тохиролцоо": хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй'."""
    v = (value or "").strip()
    return v in ("", "-", "0") or bool(_NO_INFO.match(v))


def has_value(value):
    return not is_placeholder(value)


def parse_date(value):
    """YYYY-MM-DD бөгөөд бодит огноо бол date, эс бөгөөс None."""
    if not _DATE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1 — яг ижил мөр (доод нь зөрчил); U2 — нэг staff_id өөр хүнд (доод нь зөрчил)."""
    found = []
    seen = set()
    owner = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
            continue                      # U1 хуулбарыг U2-оор дахин тоолохгүй
        seen.add(key)
        sid = r["staff_id"].strip()
        person = (r["lastname"].strip(), r["firstname"].strip())
        if sid in owner and owner[sid][1] != person:
            found.append((n, f"U2 {sid} мөр {owner[sid][0]}-д {' '.join(owner[sid][1])}-д олгогдсон"))
        else:
            owner.setdefault(sid, (n, person))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1 — заавал талбар хоосон/орлуулагч; C2 — заавал биш талбарт орлуулагч утга.
    Заавал биш талбар бүр мөсөн хоосон ('') байвал зөрчил биш."""
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_placeholder(r[f]):
                found.append((n, f"C1 {f} утгагүй ({r[f]!r})"))
        for f in OPTIONAL:
            if r[f] != "" and is_placeholder(r[f]):
                found.append((n, f"C2 {f} орлуулагч утга ({r[f]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат шалгалтыг зөвхөн утга байгаа үед (орлуулагч биш) хийнэ."""
    found = []
    for n, r in rows:
        if has_value(r["staff_id"]) and not _STAFF_ID.match(r["staff_id"]):
            found.append((n, f"V5 staff_id формат {r['staff_id']!r}"))
        email = r["email"].strip()
        if has_value(email):
            if email.count("@") > 1 and _MULTI_EMAIL.search(email):
                found.append((n, f"V2 нэг нүдэнд олон email {email!r}"))
            elif not _EMAIL.match(email):
                found.append((n, f"V1 email формат {email!r}"))
        if has_value(r["ext_phone"]) and not _PHONE.match(r["ext_phone"]):
            found.append((n, f"V6 ext_phone формат {r['ext_phone']!r}"))
        if has_value(r["room"]) and not _ROOM.match(r["room"]):
            found.append((n, f"V7 room формат {r['room']!r}"))
        for f in ("hire_date", "updated_at"):
            if has_value(r[f]) and parse_date(r[f]) is None:
                found.append((n, f"V3 {f} огноо биш/формат буруу {r[f]!r}"))
        hd = parse_date(r["hire_date"])
        if hd and hd > AS_OF:
            found.append((n, f"V4 hire_date {r['hire_date']} > as-of {AS_OF}"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1 — нэрэнд латин үсэг; K2 — нэрэнд илүү зай; K3 — education жагсаалтаас гадуур;
    K4 — job_title жагсаалтаас гадуур. (Нэрийн бичиг үсгийг толины "Хэмжүүрүүд"-ийн
    Consistency — "бичиг үсэг, ангилал, зай" — гэдгээр энд оруулсан, Validity-д давхар биш.)"""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            v = r[f]
            if not has_value(v):
                continue
            if _LATIN.search(v):
                found.append((n, f"K1 {f}-д латин үсэг {v!r}"))
            if v != v.strip() or "  " in v:
                found.append((n, f"K2 {f}-д илүү зай {v!r}"))
        if has_value(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"K3 education {r['education']!r}"))
        if has_value(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K4 job_title {r['job_title']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 — unit_id лавлахад алга; A2 — unit_name лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if not has_value(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id {uid!r} units.csv-д алга"))
        elif has_value(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid} = {units[uid]!r}, гэтэл {r['unit_name']!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 — updated_at < 2024-09-01 (2 жилээс илүү шинэчлэгдээгүй). Зааг 2024-09-01 хуучраагүй."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at {r['updated_at']} хуучирсан"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[q] for q in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
