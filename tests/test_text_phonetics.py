"""Testes das variantes fonéticas por perfil de sotaque (core.text.phonetics)."""

from sopro.core.text.phonetics import accent_variants


def test_off_profile_has_no_variants():
    assert accent_variants("school", "off") == frozenset()


def test_general_profile_epenthesis_and_drop_g():
    assert "eschool" in accent_variants("school", "pt-br-general")
    assert "buildin" in accent_variants("building", "pt-br-general")
    assert "deployedi" in accent_variants("deployed", "pt-br-general")


def test_general_profile_keeps_th_untouched():
    variants = accent_variants("think", "pt-br-general")
    assert "tink" not in variants
    assert "dink" not in variants


def test_northeast_profile_adds_th_stopping():
    variants = accent_variants("think", "pt-br-northeast")
    assert "tink" in variants
    assert "dink" in variants


def test_variants_are_filtered_by_length_and_are_deterministic():
    assert accent_variants("the", "pt-br-northeast") == frozenset()
    assert accent_variants("school", "pt-br-general") == accent_variants(
        "school", "pt-br-general"
    )
