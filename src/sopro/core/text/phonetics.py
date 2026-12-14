"""Variantes de grafia induzidas por sotaque pt-BR→EN (docs/02 §5.2).

As regras são **conservadoras** e determinísticas: transformam um token canônico
em algumas grafias que um falante brasileiro (ou o STT diante dele) pode
produzir. O matcher usa essas grafias como chaves extras quando um perfil de
sotaque está ativo; o perfil ``off`` não gera nada.

General (``pt-br-general``):
- epêntese inicial em clusters ``s`` + consoante (``school`` → ``eschool``);
- queda do ``g`` final de ``-ing`` (``building`` → ``buildin``);
- epêntese final em ``-ed`` (``deployed`` → ``deployedi``).

Nordeste (``pt-br-northeast``): inclui o geral e o ``th``→``t``/``d``.
"""

from __future__ import annotations

from sopro.core.location import ACCENT_NORTHEAST, ACCENT_OFF

PHONETIC_MIN_LENGTH = 4
_CONSONANTS = frozenset("bcdfghjklmnpqrstvwxyz")


def accent_variants(token: str, profile: str) -> frozenset[str]:
    """Grafias alternativas de ``token`` para o perfil (vazio se ``off``)."""
    if not token or profile == ACCENT_OFF:
        return frozenset()

    variants: set[str] = set()
    _common_variants(token, variants)
    if profile == ACCENT_NORTHEAST:
        _northeast_variants(token, variants)

    variants.discard(token)
    return frozenset(
        variant
        for variant in variants
        if len(variant) >= PHONETIC_MIN_LENGTH and variant.isalpha()
    )


def _common_variants(token: str, variants: set[str]) -> None:
    if len(token) >= 2 and token[0] == "s" and token[1] in _CONSONANTS:
        variants.add("e" + token)
    if token.endswith("ings") and len(token) >= 6:
        variants.add(token[:-2])
    elif token.endswith("ing") and len(token) >= 5:
        variants.add(token[:-1])
    if token.endswith("ed") and not token.endswith("eed") and len(token) >= 5:
        variants.add(token + "i")


def _northeast_variants(token: str, variants: set[str]) -> None:
    if "th" in token:
        variants.add(token.replace("th", "t"))
        variants.add(token.replace("th", "d"))
