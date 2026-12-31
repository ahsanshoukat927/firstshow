"""Phone numbers and email addresses, as fans type them and as we store them."""

import re
from dataclasses import dataclass
from typing import Literal

import phonenumbers

ContactKind = Literal["phone", "email"]
HOME_COUNTRY = "GB"

# Ofcom reserves these for fiction. They are never real, so only accepted for local testing.
TEST_NUMBER = re.compile(r"\+447700900\d{3}")
EMAIL = re.compile(r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+")


@dataclass(frozen=True)
class Contact:
    kind: ContactKind
    # E.164 for a phone, lower case for an email.
    value: str

    def __repr__(self) -> str:
        """Safe to log: never the full number or address."""
        shown = self.value[-3:] if self.kind == "phone" else self.value[self.value.index("@") :]
        return f"{self.kind} ending {shown}"


def parse_phone(text: str, *, allow_test_numbers: bool = False) -> Contact | None:
    """Numbers without a country code are read as UK numbers."""
    try:
        number = phonenumbers.parse(text, HOME_COUNTRY)
    except phonenumbers.NumberParseException:
        return None
    value = phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164)
    is_test = allow_test_numbers and TEST_NUMBER.fullmatch(value)
    return Contact("phone", value) if phonenumbers.is_valid_number(number) or is_test else None


def parse_email(text: str) -> Contact | None:
    value = text.strip().lower()
    return Contact("email", value) if len(value) <= 254 and EMAIL.fullmatch(value) else None


def parse_contact(text: str, *, allow_test_numbers: bool = False) -> Contact | None:
    if "@" in text:
        return parse_email(text)
    return parse_phone(text, allow_test_numbers=allow_test_numbers)
