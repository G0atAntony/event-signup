import re

# Номер в плане нумерации NANP (США): код региона и код станции начинаются с 2–9.
_NANP = re.compile(r"[2-9]\d{2}[2-9]\d{6}")
_ALLOWED = re.compile(r"[\d\s().+-]+")


def to_us_e164(raw: str) -> str:
    """Приводит американский номер к формату E.164 (+15551234567).

    Принимает (555) 234-5678, 555-234-5678, 5552345678, +1 555 234 5678 и похожие записи.
    Бросает ValueError, если номер не американский или записан с ошибкой.
    """
    if not _ALLOWED.fullmatch(raw.strip()):
        raise ValueError("Use a US phone number, for example (212) 555-0123")
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        raise ValueError("A US phone number has 10 digits, for example (212) 555-0123")
    if not _NANP.fullmatch(digits):
        raise ValueError("This isn't a valid US phone number")
    return f"+1{digits}"
