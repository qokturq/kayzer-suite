import pytest
from core.textutil import (
    normalize_text, tr_upper, tokenize, validate_target, contains_words,
    canonical_url, host_matches, strip_control,
)


def test_normalize_turkish_dotted_capital_i():
    assert normalize_text("İSMAİL") == "ismail"
    assert normalize_text("Işık") == "isik"
    assert normalize_text("ışık") == "isik"
    assert normalize_text("Çağlar Öğüş Şen") == "caglar ogus sen"


def test_normalize_empty():
    assert normalize_text("") == ""
    assert normalize_text(None) == ""


def test_tr_upper():
    assert tr_upper("ismail ışık") == "İSMAİL IŞIK"


def test_contains_words_whole_word_only():
    assert contains_words("Ahmet Yılmaz profili", ["ahmet", "yilmaz"])
    assert not contains_words("Kalite standartları", ["ali"])
    assert not contains_words("Ahmet Kaya", ["ahmet", "yilmaz"])


def test_validate_target():
    assert validate_target('  "Ahmet"   Yılmaz ') == "Ahmet Yılmaz"
    for bad in ["", "   ", "a", "???", "x" * 200, None]:
        with pytest.raises(ValueError):
            validate_target(bad)


def test_strip_control_removes_ansi():
    assert "\x1b" not in strip_control("a\x1b[31mred\x1b[0m")


def test_canonical_url_dedup():
    a = canonical_url("http://www.example.com/a/?utm_source=x")
    b = canonical_url("https://example.com/a")
    assert a == b


def test_host_matches_not_substring():
    assert host_matches("www.x.com", "x.com")
    assert host_matches("x.com", "x.com")
    assert not host_matches("netflix.com", "x.com")
    assert not host_matches("notgithub.com", "github.com")
