"""Internationalisation tests."""

from __future__ import annotations

import datetime as dt
import gettext
import importlib
import shutil
import subprocess
from pathlib import Path

import pytest
from freezegun import freeze_time

import humanize

LOCALE_DIR = Path(humanize.i18n.__file__).parent / "locale"

with freeze_time("2020-02-02"):
    NOW = dt.datetime.now(tz=dt.UTC)


@pytest.mark.parametrize("locale, one", [("de_DE", "eins"), ("fr_FR", "un")])
def test_update_translations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, locale: str, one: str
) -> None:
    for command in ("bash", "xgettext", "msgmerge", "msgfmt"):
        if shutil.which(command) is None:
            pytest.skip(f"Translation updates require {command}")

    root = Path(__file__).resolve().parents[1]
    source = root / "src" / "humanize"
    destination = tmp_path / "src" / "humanize"
    messages = destination / "locale" / locale / "LC_MESSAGES"
    messages.mkdir(parents=True)
    for path in source.glob("*.py"):
        shutil.copy2(path, destination)
    catalog = messages / "humanize.po"
    shutil.copy2(source / "locale" / locale / "LC_MESSAGES" / "humanize.po", catalog)
    binary = catalog.with_suffix(".mo")
    subprocess.run(["msgfmt", "--check", "-o", str(binary), str(catalog)], check=True)

    results = []
    try:
        for updated in (False, True):
            if updated:
                subprocess.run(
                    ["bash", str(root / "scripts" / "update-translations.sh")],
                    cwd=tmp_path,
                    check=True,
                )
            with binary.open("rb") as stream:
                translation = gettext.GNUTranslations(stream)
            # Replace the cached catalog so the second pass uses the updated one.
            monkeypatch.setitem(humanize.i18n._TRANSLATIONS, locale, translation)
            humanize.activate(locale)
            results.append(
                [humanize.apnumber(value) for value in range(10)]
                + [
                    humanize.ordinal(value, gender=gender)
                    for gender in ("male", "female")
                    for value in range(10)
                ]
            )
    finally:
        humanize.deactivate()

    assert results[0][1] == one
    assert results[1] == results[0]


@freeze_time("2020-02-02")
def test_i18n() -> None:
    three_seconds = NOW - dt.timedelta(seconds=3)
    one_min_three_seconds = dt.timedelta(milliseconds=67_000)

    assert humanize.naturaltime(three_seconds) == "3 seconds ago"
    assert humanize.ordinal(5) == "5th"
    assert humanize.precisedelta(one_min_three_seconds) == "1 minute and 7 seconds"

    try:
        humanize.i18n.activate("lv")
        assert humanize.naturaltime(three_seconds) == "pirms 3 sekundēm"
        assert humanize.ordinal(5) == "5."

        humanize.i18n.activate("ru_RU")
        assert humanize.naturaltime(three_seconds) == "3 секунды назад"
        assert humanize.ordinal(5) == "5ый"
        assert humanize.precisedelta(one_min_three_seconds) == "1 минута и 7 секунд"

        humanize.i18n.activate("si_LK")
        assert humanize.naturaltime(three_seconds) == "තත්පර 3කට පෙර"
        assert humanize.precisedelta(one_min_three_seconds) == "විනාඩි 1යි තත්පර 7ක්"

        humanize.i18n.activate("bn_BD")
        assert humanize.naturaltime(three_seconds) == "3 সেকেন্ড সময় আগে"
        assert humanize.precisedelta(one_min_three_seconds) == "1 মিনিট আর 7 সেকেন্ড"

        humanize.i18n.activate("tr_TR")
        assert humanize.naturaltime(three_seconds) == "3 saniye önce"
        in_three_days = NOW + dt.timedelta(days=3)
        assert humanize.naturaltime(in_three_days, when=NOW) == "3 gün sonra"

    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")

    finally:
        humanize.i18n.deactivate()
        assert humanize.naturaltime(three_seconds) == "3 seconds ago"
        assert humanize.ordinal(5) == "5th"
        assert humanize.precisedelta(one_min_three_seconds) == "1 minute and 7 seconds"


@pytest.mark.parametrize(
    "seconds, expected",
    [
        (-60, "یک دقیقه پیش"),
        (-3, "3 ثانیه پیش"),
        (0, "اکنون"),
        (3, "3 ثانیه دیگر"),
        (60, "یک دقیقه دیگر"),
    ],
)
def test_naturaltime_persian(seconds: int, expected: str) -> None:
    try:
        humanize.activate("fa_IR")
        value = NOW + dt.timedelta(seconds=seconds)
        assert humanize.naturaltime(value, when=NOW) == expected
    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")
    finally:
        humanize.deactivate()


def test_intcomma() -> None:
    number = 10_000_000

    assert humanize.intcomma(number) == "10,000,000"

    try:
        humanize.i18n.activate("de_DE")
        assert humanize.intcomma(number) == "10.000.000"
        assert humanize.intcomma(1_234_567.8901) == "1.234.567,8901"
        assert humanize.intcomma(1_234_567.89) == "1.234.567,89"
        assert humanize.intcomma("1234567,89") == "1.234.567,89"
        assert humanize.intcomma("1.234.567,89") == "1.234.567,89"
        assert humanize.intcomma("1.234.567,8") == "1.234.567,8"

        humanize.i18n.activate("fr_FR")
        assert humanize.intcomma(number) == "10 000 000"
        assert humanize.intcomma(1_234_567.89) == "1 234 567,89"
        assert humanize.intcomma("1 234 567,89") == "1 234 567,89"

        humanize.i18n.activate("pt_BR")
        assert humanize.intcomma(number) == "10.000.000"

        humanize.i18n.activate("tr_TR")
        assert humanize.intcomma(number) == "10.000.000"
        assert humanize.intcomma(1_234_567.89) == "1.234.567,89"
        assert humanize.intcomma("1234567,89") == "1.234.567,89"
        assert humanize.intcomma("1.234.567,89") == "1.234.567,89"

    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")

    finally:
        humanize.i18n.deactivate()
        assert humanize.intcomma(number) == "10,000,000"


@pytest.mark.parametrize(
    "locale, expected",
    [
        # Locales grouping with a dot and using a comma decimal separator.
        ("ca_ES", "1.234.567,89"),
        ("da_DK", "1.234.567,89"),
        ("el_GR", "1.234.567,89"),
        ("es_ES", "1.234.567,89"),
        ("eu", "1.234.567,89"),
        ("id_ID", "1.234.567,89"),
        ("nl_NL", "1.234.567,89"),
        ("sl_SI", "1.234.567,89"),
        ("vi_VN", "1.234.567,89"),
        # Locales grouping with a space and using a comma decimal separator.
        ("eo", "1 234 567,89"),
        ("fi_FI", "1 234 567,89"),
        ("nb", "1 234 567,89"),
        ("pl_PL", "1 234 567,89"),
        ("pt_PT", "1 234 567,89"),
        ("ru_RU", "1 234 567,89"),
        ("sk_SK", "1 234 567,89"),
        ("sv_SE", "1 234 567,89"),
        ("uk_UA", "1 234 567,89"),
        ("uz", "1 234 567,89"),
    ],
)
def test_intcomma_locale_separators(locale: str, expected: str) -> None:
    try:
        humanize.i18n.activate(locale)
        assert humanize.intcomma(1_234_567.89) == expected
        # The formatted output parses back to itself.
        assert humanize.intcomma(expected) == expected
        # A plain decimal string keeps its dot as a decimal point, even in
        # locales that group with a dot: it must not become 100x too big.
        assert humanize.intcomma("1234567.89") == expected
        assert humanize.intcomma("1234.5") == humanize.intcomma(1234.5)
        # "0.123" looks like a group of three, but a grouped number never
        # starts with a lone 0, so the dot stays a decimal point.
        assert humanize.intcomma("0.123") == humanize.intcomma(0.123)
        # A grouped integer string still parses as grouped.
        assert humanize.intcomma(expected.split(",")[0]) == expected.split(",")[0]
    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")
    finally:
        humanize.i18n.deactivate()


def test_naturaldelta() -> None:
    seconds = 1234 * 365 * 24 * 60 * 60

    assert humanize.naturaldelta(seconds) == "1,234 years"

    try:
        humanize.i18n.activate("fr_FR")
        assert humanize.naturaldelta(seconds) == "1 234 ans"
        humanize.i18n.activate("es_ES")
        assert humanize.naturaldelta(seconds) == "1.234 años"

    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")

    finally:
        humanize.i18n.deactivate()
        assert humanize.naturaldelta(seconds) == "1,234 years"


@pytest.mark.parametrize(
    "locale, number, expected_result",
    [
        # Quadrillion is 10**15, or a thousand times a trillion.
        ("zh_CN", 10**12, "1.0 兆"),
        ("zh_CN", 10**15 - 1, "1.0 千万亿"),
        ("zh_CN", 10**15, "1.0 千万亿"),
        ("zh_CN", 2 * 10**15, "2.0 千万亿"),
        ("zh_CN", -(10**15), "-1.0 千万亿"),
        ("zh_CN", 10**18, "1.0 百京"),
        ("zh_HK", 10**12, "1.0 兆"),
        ("zh_HK", 10**15 - 1, "1.0 千萬億"),
        ("zh_HK", 10**15, "1.0 千萬億"),
        ("zh_HK", 2 * 10**15, "2.0 千萬億"),
        ("zh_HK", -(10**15), "-1.0 千萬億"),
        ("zh_HK", 10**18, "1.0 百京"),
        # Italian uses comma as decimal separator
        ("it_IT", 1_000_000, "1,0 milione"),
        ("it_IT", 1_200_000, "1,2 milioni"),
        ("it_IT", 1_000_000_000, "1,0 miliardo"),
        ("it_IT", 3_500_000_000, "3,5 miliardi"),
        # Turkish uses comma as decimal separator
        ("tr_TR", 1_000_000, "1,0 milyon"),
        ("tr_TR", 1_200_000, "1,2 milyon"),
        # Sinhala uses borrowed scale words with a dot decimal separator
        ("si_LK", 1_000_000, "1.0 මිලියන"),
        ("si_LK", 1_200_000, "1.2 මිලියන"),
        ("si_LK", 3_500_000_000, "3.5 බිලියන"),
        # Spanish (Spain) uses comma as decimal separator
        ("es_ES", 1_000_000, "1,0 millón"),
        ("es_ES", 3_500_000, "3,5 millones"),
        ("es_ES", 1_000_000_000, "1,0 mil millones"),
        ("es_ES", 1_200_000_000, "1,2 miles de millones"),
        ("es_ES", 1_000_000_000_000, "1,0 billón"),
        ("es_ES", 6_700_000_000_000, "6,7 billones"),
        # Latvian uses comma as decimal separator
        ("lv", 1_000, "1,0 tūkstotis"),
        ("lv", 1_200, "1,2 tūkstoši"),
        ("lv", 2_000, "2,0 tūkstoši"),
        ("lv", 11_000, "11,0 tūkstoši"),
        ("lv", 21_000, "21,0 tūkstotis"),
        ("lv", 1_000_000, "1,0 miljons"),
        ("lv", 2_000_000, "2,0 miljoni"),
        ("lv", 11_000_000, "11,0 miljoni"),
        ("lv", 21_000_000, "21,0 miljons"),
        ("bn_BD", 2_000_000, "2.0 মিলিয়ন"),
        ("bn_BD", 1_000_000_000_000_000_000_000_000_000_000, "1.0 ননিলিয়ন"),
        ("bn_BD", 1_000_000_000_000_000_000_000_000_000_000_000, "1.0 ডেসিলিয়ন"),
        ("bn_BD", 10**100, "1.0 গুগল"),
        ("fr_FR", "1_000", "1,0 mille"),
        ("fr_FR", "12_400", "12,4 milles"),
        ("fr_FR", "12_490", "12,5 milles"),
        ("fr_FR", "1_000_000", "1,0 million"),
        ("fr_FR", "-1_000_000", "-1,0 million"),
        ("fr_FR", "1_200_000", "1,2 millions"),
        ("fr_FR", "1_290_000", "1,3 millions"),
        ("fr_FR", "999_999_999", "1,0 milliard"),
        ("fr_FR", "1_000_000_000", "1,0 milliard"),
        ("fr_FR", "-1_000_000_000", "-1,0 milliard"),
        ("fr_FR", "2_000_000_000", "2,0 milliards"),
        ("fr_FR", "999_999_999_999", "1,0 billion"),
        ("fr_FR", "1_000_000_000_000", "1,0 billion"),
        ("fr_FR", "6_000_000_000_000", "6,0 billions"),
        ("fr_FR", "-6_000_000_000_000", "-6,0 billions"),
        ("fr_FR", "999_999_999_999_999", "1,0 billiard"),
        ("fr_FR", "1_000_000_000_000_000", "1,0 billiard"),
        ("fr_FR", "1_300_000_000_000_000", "1,3 billiards"),
        ("fr_FR", "-1_300_000_000_000_000", "-1,3 billiards"),
        ("fr_FR", "3_500_000_000_000_000_000_000", "3,5 trilliards"),
        ("fr_FR", "8_100_000_000_000_000_000_000_000_000_000_000", "8,1 quintilliards"),
        (
            "fr_FR",
            "-8_100_000_000_000_000_000_000_000_000_000_000",
            "-8,1 quintilliards",
        ),
        (
            "fr_FR",
            1_000_000_000_000_000_000_000_000_000_000_000_000,
            "1000,0 quintilliards",
        ),
        (
            "fr_FR",
            1_100_000_000_000_000_000_000_000_000_000_000_000,
            "1100,0 quintilliards",
        ),
        (
            "fr_FR",
            2_100_000_000_000_000_000_000_000_000_000_000_000,
            "2100,0 quintilliards",
        ),
    ],
)
def test_intword_i18n(locale: str, number: int, expected_result: str) -> None:
    try:
        humanize.i18n.activate(locale)
    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")
    else:
        assert humanize.intword(number) == expected_result
    finally:
        humanize.i18n.deactivate()


@pytest.mark.parametrize(
    "locale, value, expected_result",
    [
        ("fr_FR", 1, "1 octet"),
        ("fr_FR", 42, "42 octets"),
        ("fa_IR", 0, "0 بایت"),
        ("fa_IR", 1, "1 بایت"),
        ("fa_IR", -1, "-1 بایت"),
        ("fa_IR", 42, "42 بایت"),
        ("fa_IR", -42, "-42 بایت"),
        ("si_LK", 1, "බයිට් 1"),
        ("si_LK", 42, "බයිට් 42"),
        ("bn_BD", 1, "1 বাইট"),
        ("bn_BD", 42, "42 বাইট"),
        ("fr_FR", 42_000, "42.0 Ko"),
        ("fr_FR", 42_000_000, "42.0 Mo"),
        ("fr_FR", 42_000_000_000, "42.0 Go"),
        ("fr_FR", -42_000, "-42.0 Ko"),
    ],
)
def test_naturalsize_i18n(locale: str, value: float, expected_result: str) -> None:
    try:
        humanize.i18n.activate(locale)
    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")
    else:
        assert humanize.naturalsize(value) == expected_result
    finally:
        humanize.i18n.deactivate()


def test_naturalsize_i18n_binary() -> None:
    try:
        humanize.i18n.activate("fr_FR")
    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")
    else:
        assert humanize.naturalsize(3000, binary=True) == "2.9 Kio"
    finally:
        humanize.i18n.deactivate()


@pytest.mark.parametrize(
    "locale, days, expected_result",
    [
        ("bn_BD", 365, "এক বছর"),
        ("bn_BD", 370, "1 বছর, 5 দিন"),
        ("bn_BD", 396, "1 বছর, 1 মাস"),
        ("bn_BD", 425, "1 বছর, 2 মাস"),
    ],
)
def test_naturaldelta_one_year_i18n(
    locale: str, days: int, expected_result: str
) -> None:
    try:
        humanize.i18n.activate(locale)
    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")
    else:
        assert humanize.naturaldelta(dt.timedelta(days=days)) == expected_result
    finally:
        humanize.i18n.deactivate()


@pytest.mark.parametrize(
    "locale, expected_result",
    [
        ("ar", "5 خامس"),
        ("ar_SA", "5 خامس"),
        ("fr", "5e"),
        ("fr_FR", "5e"),
        ("pt", "5º"),
        ("pt_BR", "5º"),
        ("pt_PT", "5º"),
    ],
)
def test_langauge_codes(locale: str, expected_result: str) -> None:
    try:
        humanize.i18n.activate(locale)
    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")
    else:
        assert humanize.ordinal(5) == expected_result
    finally:
        humanize.i18n.deactivate()


@pytest.mark.parametrize(
    "locale, number, gender, expected_result",
    [
        ("fr_FR", 1, "male", "1er"),
        ("fr_FR", 1, "female", "1ère"),
        ("fr_FR", 2, "male", "2e"),
        ("es_ES", 1, "male", "1º"),
        ("es_ES", 5, "female", "5ª"),
        ("it_IT", 3, "male", "3º"),
        ("it_IT", 8, "female", "8ª"),
    ],
)
def test_ordinal_genders(
    locale: str, number: int, gender: str, expected_result: str
) -> None:
    try:
        humanize.i18n.activate(locale)
    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")
    else:
        assert humanize.ordinal(number, gender=gender) == expected_result
    finally:
        humanize.i18n.deactivate()


def test_default_locale_path_defined__spec__() -> None:
    i18n = importlib.import_module("humanize.i18n")
    assert i18n._get_default_locale_path() is not None


def test_default_locale_path_none__spec__(monkeypatch: pytest.MonkeyPatch) -> None:
    i18n = importlib.import_module("humanize.i18n")
    monkeypatch.setattr(i18n, "__spec__", None)
    assert i18n._get_default_locale_path() is None


def test_default_locale_path_undefined__file__(monkeypatch: pytest.MonkeyPatch) -> None:
    i18n = importlib.import_module("humanize.i18n")
    monkeypatch.delattr(i18n, "__spec__")
    assert i18n._get_default_locale_path() is None


class TestActivate:
    expected_msg = (
        "Humanize cannot determinate the default location of the"
        " 'locale' folder. You need to pass the path explicitly."
    )

    def test_default_locale_path_null__spec__(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        i18n = importlib.import_module("humanize.i18n")
        monkeypatch.setattr(i18n, "__spec__", None)

        with pytest.raises(FileNotFoundError, match=self.expected_msg):
            i18n.activate("ru_RU")

    def test_default_locale_path_undefined__spec__(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        i18n = importlib.import_module("humanize.i18n")
        monkeypatch.delattr(i18n, "__spec__")

        with pytest.raises(FileNotFoundError, match=self.expected_msg):
            i18n.activate("ru_RU")

    @freeze_time("2020-02-02")
    def test_en_locale(self) -> None:
        three_seconds = NOW - dt.timedelta(seconds=3)
        test_str = humanize.naturaltime(three_seconds)

        humanize.i18n.activate("en_US")
        assert test_str == humanize.naturaltime(three_seconds)

        humanize.i18n.activate("en_GB")
        assert test_str == humanize.naturaltime(three_seconds)

        humanize.i18n.deactivate()

    @freeze_time("2020-02-02")
    def test_none_locale(self) -> None:
        three_seconds = NOW - dt.timedelta(seconds=3)

        try:
            humanize.i18n.activate("fr")
            assert humanize.naturaltime(three_seconds) == "il y a 3 secondes"

            humanize.i18n.activate(None)
            test_str = humanize.naturaltime(three_seconds)
            assert test_str == "3 seconds ago"
        except FileNotFoundError:
            pytest.skip("Generate .mo with tox -e compile-translations")

        finally:
            humanize.i18n.deactivate()

        assert test_str == humanize.naturaltime(three_seconds)


@pytest.mark.parametrize(
    "locale", sorted(p.name for p in LOCALE_DIR.iterdir() if p.is_dir())
)
def test_intword_unit_has_no_format_placeholder(locale: str) -> None:
    try:
        humanize.i18n.activate(locale)
        for value in (1_000, 1_000_000, 1_000_000_000, 10**12, 10**15, 10**100):
            assert "%" not in humanize.intword(value)
    except FileNotFoundError:
        pytest.skip("Generate .mo with tox -e compile-translations")
    finally:
        humanize.i18n.deactivate()
