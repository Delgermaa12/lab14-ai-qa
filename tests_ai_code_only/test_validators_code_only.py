"""
Туршилт: AI-д ЗӨВХӨН кодыг (docstring-гүй) өгч бичүүлсэн тестүүд
(Claude Opus 5.5, 2026-12-17). AI кодын одоогийн үйлдлийг "зөв" гэж үзсэн.
"""
from validators import is_valid_email, password_strength


def test_email_with_at_is_valid():
    assert is_valid_email("user@example.com") is True


def test_email_without_at_is_invalid():
    assert is_valid_email("userexample.com") is False


def test_test_com_is_invalid():
    assert is_valid_email("user@test.com") is False


def test_email_only_needs_at_sign():
    # Код зөвхөн '@' байгаа эсэхийг шалгадаг
    assert is_valid_email("user@localhost") is True


def test_email_empty_local_part_allowed():
    assert is_valid_email("@example.com") is True


def test_email_multiple_at_allowed():
    assert is_valid_email("a@b@c.com") is True


def test_uppercase_test_com_not_blocked():
    # endswith нь том/жижиг үсэг ялгадаг
    assert is_valid_email("A@TEST.COM") is True


def test_short_password_weak():
    assert password_strength("abc1") == "weak"


def test_letters_and_digits_strong():
    assert password_strength("abcdefg1") == "strong"


def test_letters_only_medium():
    assert password_strength("abcdefgh") == "medium"


def test_digits_only_medium():
    assert password_strength("12345678") == "medium"


def test_symbols_only_medium():
    assert password_strength("!!!!!!!!") == "medium"
