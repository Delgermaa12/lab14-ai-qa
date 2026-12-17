"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (check_accuracy, check_completeness, check_consistency,
                         check_timeliness, check_uniqueness, check_validity, k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []

def codes(found):
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness U2
def test_u2_same_id_different_person_lower_row_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_exact_duplicate_is_u1_not_double_counted_as_u2():
    rows = rows_of(row(), row())
    assert codes(check_uniqueness(rows)) == [(3, "U1")]


def test_u2_same_person_same_id_other_fields_differ_is_not_u2():
    # Нэг хүн (ижил овог нэр) — U2 биш
    rows = rows_of(row(), row(room="305"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
def test_c1_empty_required_email_is_found():
    assert codes(check_completeness(rows_of(row(email="")))) == [(2, "C1")]


def test_c2_placeholders_in_optional_fields_are_found():
    rows = rows_of(row(room="мэдээлэл байхгүй"), row(room="мэдээлэл байхгvй"),  # латин v
                   row(ext_phone="0"), row(room="-"), row(room=" "))
    assert [n for n, _ in check_completeness(rows)] == [2, 3, 4, 5, 6]


def test_completeness_clean_row_and_truly_empty_optional_are_not_violations():
    rows = rows_of(row(), row(ext_phone="", room=""))
    assert check_completeness(rows) == []


# ------------------------------------------------------------------ Validity
def test_v1_bad_email_formats_are_found():
    rows = rows_of(row(email="a@example"), row(email="a@@example.edu"),
                   row(email="aexample.edu"), row(email="a@example.edu."))
    assert codes(check_validity(rows)) == [(2, "V1"), (3, "V1"), (4, "V1"), (5, "V1")]


def test_v2_multiple_emails_in_one_cell_are_found():
    rows = rows_of(row(email="a@example.edu; b@example.edu"), row(email="a@example.edu b@example.edu"))
    assert codes(check_validity(rows)) == [(2, "V2"), (3, "V2")]


def test_v3_v4_dates():
    rows = rows_of(row(hire_date="2019/03/15"), row(hire_date="2026-13-01"),
                   row(hire_date="2026-09-02"))
    assert codes(check_validity(rows)) == [(2, "V3"), (3, "V3"), (4, "V4")]


def test_v4_hire_date_equal_to_as_of_is_valid():
    # Зааг: as-of огноо өөрөө "хойш" биш
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


def test_v_phone_room_staff_id_formats():
    rows = rows_of(row(ext_phone="123"), row(room="30"), row(room="304A"), row(staff_id="S1001"))
    assert codes(check_validity(rows)) == [(2, "V6"), (3, "V7"), (4, "V7"), (5, "V5")]


def test_validity_clean_rows_and_placeholders_are_not_validity_violations():
    # 321а — кирилл жижиг үсэгтэй өрөө зөв; орлуулагч утга Completeness-д л тоологдоно
    rows = rows_of(row(), row(room="321а"), row(email=""), row(ext_phone="0"), row(ext_phone="", room=""))
    assert check_validity(rows) == []


# ------------------------------------------------------------------ Consistency
def test_k1_latin_letter_in_name_is_found():
    # "Tэмүүлэн" — эхний T латин; "Жaргал" — a латин
    rows = rows_of(row(firstname="Tэмүүлэн"), row(lastname="Жaргал"))
    assert codes(check_consistency(rows)) == [(2, "K1"), (3, "K1")]


def test_k2_extra_spaces_in_name_are_found():
    rows = rows_of(row(lastname=" Сүх"), row(firstname="Бат "), row(firstname="Нямдорж  "))
    assert codes(check_consistency(rows)) == [(2, "K2"), (3, "K2"), (4, "K2")]


def test_k3_k4_values_outside_controlled_lists_are_found():
    rows = rows_of(row(education="магистр"), row(education="Магистр "), row(education="MSc"),
                   row(job_title="Лектор"))
    assert codes(check_consistency(rows)) == [(2, "K3"), (3, "K3"), (4, "K3"), (5, "K4")]


def test_consistency_clean_rows_with_hyphen_and_all_list_values_are_ok():
    rows = rows_of(row(lastname="Бат-Эрдэнэ"), row(education="Бакалавр", job_title="Нягтлан бодогч"),
                   row(education="Доктор", job_title="Дэд профессор"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a2_unit_name_mismatch_is_found():
    rows = rows_of(row(unit_name="Программ хангамжийн тэнхим"))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2")]


def test_a1_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_accuracy_matching_reference_is_ok():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_updated_before_boundary_is_stale():
    rows = rows_of(row(updated_at="2024-08-31"), row(updated_at="2019-11-13"))
    assert codes(check_timeliness(rows)) == [(2, "T1"), (3, "T1")]


def test_t1_boundary_2024_09_01_is_not_stale():
    # Зааг: "< 2024-09-01" тул яг 2024-09-01 хуучраагүй
    rows = rows_of(row(updated_at="2024-09-01"), row(updated_at="2026-03-01"))
    assert check_timeliness(rows) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combination_is_reported():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_all_combinations_shared_reports_nothing():
    rows = rows_of(row(), row(staff_id="S10002"))
    assert k_anonymity(rows) == []
