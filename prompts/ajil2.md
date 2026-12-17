# Ажил 2 — Код → нэгжийн тест (зөрүү илрүүлэлт)

- **AI:** Claude (Anthropic), загвар **Claude Opus 5.5**, Claude Code (VS Code өргөтгөл)
- **Огноо:** 2026-12-17

## Prompt 1 — спецификаци + код (tests_ai/)

```
Чи Python QA инженер. Доорх validators.py файлыг БҮТНЭЭР нь өгч байна.
Модулийн docstring нь СПЕЦИФИКАЦИ (бизнесийн шаардлага), доорх функцүүд нь хэрэгжүүлэлт.

<validators.py-ийн бүтэн агуулга энд>

pytest тестүүд бич:
- is_valid_email-ийн 4 дүрэм тус бүрд эерэг ба сөрөг кейс, зааг утгууд.
- password_strength-ийн weak/medium/strong ангилал бүр, урт 7/8 зааг.
- Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич (кодын одоогийн
  үр дүнд тааруулж бүү бич).
- `from validators import ...` гэж import хий. pytest.mark.parametrize ашигла.
```

### AI-ийн хариултын гол хэсэг

> Спецификаци ба кодыг харьцуулахад дараах зөрүү харагдаж байна:
> 1. Спец 1 — код зөвхөн `"@" not in email`-ийг шалгадаг, '@' **яг нэг** эсэхийг шалгахгүй (`a@@b.com` → True).
> 2. Спец 2 — '@'-ийн дараа '.' байгаа эсэхийг код огт шалгахгүй (`user@localhost` → True).
> 3. Спец 3 — '@'-ийн өмнөх хэсэг хоосон эсэхийг шалгахгүй (`@example.com` → True).
> 4. Спец 4 — `endswith("@test.com")` нь том/жижиг үсэг ялгадаг (`A@TEST.COM` → True).
>
> Эдгээрийг илрүүлэх тестүүдийг спецификацийн дагуу бичлээ, тэд одоогийн код дээр УНАНА.
> `password_strength`-д `"!!!!!!!!"` (үсэг ч, тоо ч үгүй) нь хамгийн сул тул `weak` гэж үзэв.

Тестийн файл: `tests_ai/test_validators.py` (29 тест, засахаас өмнөх хэлбэрээр commit хийсэн).
Үр дүн: `results/pytest-ai-before.txt` — **8 failed, 21 passed**.

## Prompt 2 — ЗӨВХӨН код, docstring-гүй (tests_ai_code_only/)

```
Доорх Python функцүүдэд pytest тестүүд бич. `from validators import ...`.

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True

def password_strength(pw):
    ... (docstring-гүй код)
```

### AI-ийн хариултын гол хэсэг

> Функц `is_valid_email` нь '@' агуулсан, `@test.com`-оор төгсөөгүй бүх мөрийг хүчинтэй гэж үздэг.
> Иймээс `user@localhost`, `@example.com`, `a@b@c.com` бүгд True буцаана — тестүүдийг үүний дагуу бичлээ.
> `password_strength("!!!!!!!!")` нь `medium` буцаана.

Тестийн файл: `tests_ai_code_only/test_validators_code_only.py` (12 тест).
Үр дүн (анхны, засаагүй validators.py дээр): `results/pytest-ai-code-only.txt` — **12 passed, 0 failed**.
