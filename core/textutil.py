"""Metin / URL yardımcıları (Türkçe duyarlı, platformdan bağımsız)."""
import re
import unicodedata
from typing import List
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

MAX_TARGET_LEN = 80
MIN_TARGET_LEN = 2

_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]")
_TRACKING_PARAMS = {"fbclid", "gclid", "igshid", "ref", "ref_src", "mc_cid", "mc_eid"}


def strip_control(text: str) -> str:
    """Kontrol karakterlerini (ANSI ESC dahil) boşluğa çevirir."""
    if not text:
        return ""
    return re.sub(r"\s+", " ", _CONTROL_RE.sub(" ", str(text))).strip()


def normalize_text(text: str) -> str:
    """Küçük harf + Türkçe karakterleri ASCII'ye indirger.

    Önemli: 'İ'.lower() iki karakter ürettiği için Türkçe harfler
    küçültmeden ÖNCE eşlenir.
    """
    if not text:
        return ""
    text = unicodedata.normalize("NFC", str(text))
    text = text.translate(str.maketrans({"İ": "i", "I": "i", "ı": "i"}))
    text = text.casefold()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return text.replace("ı", "i")


def tr_upper(text: str) -> str:
    """Türkçe kurallı büyük harf (i→İ, ı→I)."""
    return str(text).translate(str.maketrans({"i": "İ", "ı": "I"})).upper()


def tokenize(text: str) -> List[str]:
    """Normalize edilmiş metni harf/rakam kelimelerine böler."""
    return re.findall(r"[a-z0-9]+", normalize_text(text))


def validate_target(raw: str) -> str:
    """Hedef ismi temizler; geçersizse ValueError fırlatır."""
    cleaned = strip_control(raw or "")
    cleaned = cleaned.replace('"', " ").replace("'", " ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) < MIN_TARGET_LEN:
        raise ValueError(f"Hedef en az {MIN_TARGET_LEN} karakter olmalıdır.")
    if len(cleaned) > MAX_TARGET_LEN:
        raise ValueError(f"Hedef en fazla {MAX_TARGET_LEN} karakter olabilir.")
    if not tokenize(cleaned):
        raise ValueError("Hedef en az bir harf veya rakam içermelidir.")
    return cleaned


def contains_words(haystack: str, words: List[str]) -> bool:
    """Tüm kelimeler haystack içinde TAM KELİME olarak geçiyor mu?"""
    tokens = set(tokenize(haystack))
    return bool(words) and all(w in tokens for w in words)


def canonical_url(url: str) -> str:
    """Tekilleştirme için URL'yi kanonik forma indirger."""
    try:
        parts = urlsplit((url or "").strip())
    except ValueError:
        return (url or "").strip().lower()
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    path = parts.path.rstrip("/") or ""
    query = urlencode(sorted(
        (k, v) for k, v in parse_qsl(parts.query)
        if not k.lower().startswith("utm_") and k.lower() not in _TRACKING_PARAMS
    ))
    return urlunsplit(("https", host, path, query, ""))


def host_matches(host: str, domain: str) -> bool:
    """host == domain veya domain'in alt alan adı mı? (alt dize DEĞİL)"""
    host = (host or "").lower().rstrip(".")
    return host == domain or host.endswith("." + domain)
