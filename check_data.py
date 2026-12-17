#!/usr/bin/env python3
"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанар шалгах скрипт.

Ажиллуулах:  python3 check_data.py users.csv
Мөрийн дугаар: толгой = 1, эхний өгөгдөл = 2 (Ажил 5-ын адил).

Шалгалтууд: мөрийн тоо, хоосон талбар, и-мэйлийн формат, и-мэйлийн давхардал,
насны муж (0 < age < 120). Асуудал олдвол exit code 1.
"""
import csv
import re
import sys

FIELDS = ["name", "email", "age", "country", "role"]
EXPECTED_ROWS = 20
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def check(path):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            problems.append(f"Толгой мөр: {reader.fieldnames} — хүлээгдэж буй {FIELDS}")
        rows = list(enumerate(reader, start=2))

    # 1. Мөрийн тоо
    if len(rows) != EXPECTED_ROWS:
        problems.append(f"Мөрийн тоо: {len(rows)} — хүлээгдэж буй {EXPECTED_ROWS}")

    emails = {}
    for n, r in rows:
        # 2. Хоосон талбар (зөвхөн зайтайг ч хоосон гэж үзнэ)
        for field in FIELDS:
            if (r.get(field) or "").strip() == "":
                problems.append(f"Мөр {n}: {field} хоосон")

        # 3. И-мэйлийн формат (хоосон бол дээр бүртгэгдсэн)
        email = (r.get("email") or "").strip()
        if email and not EMAIL_RE.match(email):
            problems.append(f"Мөр {n}: email={email!r} — формат буруу")
        if email:
            emails.setdefault(email.lower(), []).append(n)

        # 4. Насны муж 0 < age < 120
        age = (r.get("age") or "").strip()
        if age:
            try:
                a = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age!r} — бүхэл тоо биш")
            else:
                if not 0 < a < 120:
                    problems.append(f"Мөр {n}: age={a} — мужаас гадуур")

    # 5. И-мэйлийн давхардал (том/жижиг үсэг ялгахгүй)
    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append(f"Мөр {', '.join(map(str, lines))}: {email} давхардсан")

    print(f"Файл: {path}, өгөгдлийн мөр: {len(rows)}")
    for p in problems:
        print("  " + p)
    print(f"Нийт асуудал: {len(problems)}" if problems else "Асуудал олдсонгүй — цэвэр.")
    return len(problems)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py users.csv")
    sys.exit(1 if check(sys.argv[1]) else 0)
