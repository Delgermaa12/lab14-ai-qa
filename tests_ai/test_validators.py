"""
AI-аар үүсгэсэн тестүүд (Claude Opus 5.5, 2026-12-17).
Оролт: validators.py БҮТНЭЭРЭЭ (docstring-спецификаци + код).
Заавар: "код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич".
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
# Спец 1-4 бүгд биелсэн хүчинтэй хаягууд
@pytest.mark.parametrize("email", [
    "user@example.com",
    "a@b.co",
    "first.last@mail.example.mn",
    "user+tag@example.org",
])
def test_valid_emails_are_accepted(email):
    assert is_valid_email(email) is True


# Спец 1: '@' яг НЭГ байх ёстой
def test_missing_at_is_rejected():
    assert is_valid_email("user.example.com") is False


@pytest.mark.parametrize("email", ["a@@b.com", "a@b@c.com"])
def test_more_than_one_at_is_rejected(email):
    assert is_valid_email(email) is False


# Спец 2: '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.'
@pytest.mark.parametrize("email", ["user@localhost", "first.last@example"])
def test_domain_without_dot_is_rejected(email):
    assert is_valid_email(email) is False


def test_domain_starting_with_dot_follows_literal_spec():
    # ЗАССАН (спецификаци тодорхойгүй): AI анх False гэж хүлээсэн.
    # Спец 2 зөвхөн "'@'-ийн дараа дор хаяж нэг '.'" гэдэг — ".com" үүнийг хангана.
    # Толинд байхгүй "домэйн нэр хоосон биш" дүрмийг зохиохгүй, шууд утгаар нь True.
    # README-ийн "Тодруулах асуулт"-д бүртгэсэн.
    assert is_valid_email("a@.com") is True


# Спец 3: '@'-ийн өмнөх хэсэг хоосон биш
def test_empty_local_part_is_rejected():
    assert is_valid_email("@example.com") is False


# Спец 4: test.com домэйныг хүлээж авахгүй
def test_test_com_domain_is_rejected():
    assert is_valid_email("user@test.com") is False


def test_test_com_domain_uppercase_is_rejected():
    # Домэйн нэр том/жижиг үсэг ялгадаггүй
    assert is_valid_email("A@TEST.COM") is False


def test_similar_domain_is_not_confused_with_test_com():
    # mytest.com нь test.com биш
    assert is_valid_email("user@mytest.com") is True


def test_empty_string_is_rejected():
    assert is_valid_email("") is False


# ------------------------------------------------------------ password_strength
@pytest.mark.parametrize("pw", ["", "a", "abc123", "abcd123"])
def test_shorter_than_8_is_weak(pw):
    assert password_strength(pw) == "weak"


def test_exactly_8_with_letter_and_digit_is_strong():
    # Зааг: урт == 8
    assert password_strength("abcdefg1") == "strong"


def test_7_with_letter_and_digit_is_still_weak():
    # Зааг: урт == 7
    assert password_strength("abcdef1") == "weak"


@pytest.mark.parametrize("pw", ["abcdefgh", "ABCDEFGHIJ"])
def test_letters_only_is_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", ["12345678", "0000000000"])
def test_digits_only_is_medium(pw):
    assert password_strength(pw) == "medium"


def test_symbols_only_is_medium():
    # ЗАССАН (тестийн алдаа): AI "weak" гэж хүлээсэн. Спец: 'weak' зөвхөн урт < 8;
    # урт >= 8 бөгөөд тоо ЭСВЭЛ үсэг дутуу бол 'medium'.
    assert password_strength("!!!!!!!!") == "medium"


@pytest.mark.parametrize("pw", ["Passw0rd!", "longpassword2026", "нууцүг2026"])
def test_letter_and_digit_long_is_strong(pw):
    assert password_strength(pw) == "strong"
