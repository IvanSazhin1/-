from __future__ import annotations

from dataclasses import dataclass
from typing import Optional



def _shift_char_caesar(ch: str, shift: int) -> str:
    """Сдвиг"""
    alphabets = [
        ("a", "z"), ("A", "Z"),
        ("а", "я"), ("А", "Я"),
    ]
    for start, end in alphabets:
        if start <= ch <= end:
            start_code = ord(start)
            end_code = ord(end)
            size = end_code - start_code + 1
            pos = ord(ch) - start_code
            new_pos = (pos + shift) % size
            return chr(start_code + new_pos)
    return ch

def caesar_encrypt(text: str, shift: int) -> str:
    return "".join(_shift_char_caesar(ch, shift) for ch in text)

def caesar_decrypt(text: str, shift: int) -> str:
    return caesar_encrypt(text, -shift)


def _atbash_char(ch: str) -> str:
    """Отражение алфавита"""
    alphabets = [
        ("a", "z"), ("A", "Z"),
        ("а", "я"), ("А", "Я"),
    ]
    for start, end in alphabets:
        if start <= ch <= end:
            start_code = ord(start)
            end_code = ord(end)
            mirrored = end_code - (ord(ch) - start_code)
            return chr(mirrored)
    return ch

def atbash_encrypt(text: str) -> str:
    return "".join(_atbash_char(ch) for ch in text)

def atbash_decrypt(text: str) -> str:
    return atbash_encrypt(text)


#  дескриптор

@dataclass(frozen=True)
class CipherConfig:
    algo: str  # "caesar" или "atbash"
    shift: int = 3 # только для caesar
    store_encrypted: bool = True


class CipherField:
    def __init__(self, config: CipherConfig):
        self.config = config
        self.private_name: Optional[str] = None

    def __set_name__(self, owner, name: str):
        self.private_name = "_" + name

    def _encrypt(self, plain: str) -> str:
        if self.config.algo == "caesar":
            return caesar_encrypt(plain, self.config.shift)
        if self.config.algo == "atbash":
            return atbash_encrypt(plain)
        raise ValueError(f"Unknown algo: {self.config.algo}")

    def _decrypt(self, cipher: str) -> str:
        if self.config.algo == "caesar":
            return caesar_decrypt(cipher, self.config.shift)
        if self.config.algo == "atbash":
            return atbash_decrypt(cipher)
        raise ValueError(f"Unknown algo: {self.config.algo}")

    def __set__(self, instance, value: str):
        if self.private_name is None:
            raise AttributeError("Descriptor not initialized (__set_name__ not called).")
        if not isinstance(value, str):
            raise TypeError("Value must be a string.")

        enc = self._encrypt(value)
        if self.config.store_encrypted:
            setattr(instance, self.private_name, enc)
        else:
            setattr(instance, self.private_name, value)

    def __get__(self, instance, owner):
        if instance is None:
            return self
        if self.private_name is None:
            raise AttributeError("Descriptor not initialized (__set_name__ not called).")

        stored = getattr(instance, self.private_name, "")
        if not isinstance(stored, str):
            raise TypeError("Stored value must be a string.")

        if self.config.store_encrypted:
            return self._decrypt(stored)
        return stored

    def encrypt(self, text: str) -> str:
        return self._encrypt(text)

    def decrypt(self, text: str) -> str:
        return self._decrypt(text)


# пример

class SecretMessages:
    caesar_text = CipherField(CipherConfig(algo="caesar", shift=5, store_encrypted=True))
    atbash_text = CipherField(CipherConfig(algo="atbash", store_encrypted=True))

    def __init__(self):
        self._caesar_text = ""
        self._atbash_text = ""

    def raw_storage(self) -> dict:
        return {
            "caesar_stored": self._caesar_text,
            "atbash_stored": self._atbash_text,
        }


if __name__ == "__main__":
    s = SecretMessages()

    s.caesar_text = "Саламалейкум"
    s.atbash_text = "Алга казахстан"

    print("расшифрованное:")
    print("caesar_text:", s.caesar_text)
    print("atbash_text:", s.atbash_text)

    print("зашифрованное:")
    print(s.raw_storage())

    #шифровка/дешифровка через дескриптор:
    print("Caesar encrypt:", SecretMessages.caesar_text.encrypt("ABC xyz Привет"))
    print("Caesar decrypt:", SecretMessages.caesar_text.decrypt("FGH cde Фхнжйч"))
    print("Atbash encrypt:", SecretMessages.atbash_text.encrypt("ABC xyz Привет"))