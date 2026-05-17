"""Lightweight Accept-Language resolver shared by surveys/recommendations/dashboard views.

Phase 2 i18n keeps backend work intentionally narrow: no LocaleMiddleware,
no gettext .po files. Endpoints that serve translatable content opt in by
calling :func:`resolve_language` on the incoming request.
"""

from __future__ import annotations

import re
from typing import Literal

SupportedLanguage = Literal["vi", "en"]

_SUPPORTED: tuple[SupportedLanguage, ...] = ("vi", "en")
_DEFAULT_LANGUAGE: SupportedLanguage = "vi"
_TAG_RE = re.compile(r"^\s*([A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})*)\s*(?:;\s*q\s*=\s*([0-9.]+))?\s*$")


def resolve_language(request) -> SupportedLanguage:
    """Return ``"en"`` only when ``en`` clearly outranks ``vi`` in Accept-Language.

    Behaviour:
    - Missing / empty / unparsable header → ``"vi"``.
    - Header lists ``en`` with a higher q-value than ``vi`` → ``"en"``.
    - Header lists ``en`` without ``vi`` mentioned → ``"en"``.
    - Anything else (including ``vi,en;q=0.8``) → ``"vi"``.
    """

    header = ""
    meta = getattr(request, "META", None)
    if isinstance(meta, dict):
        header = meta.get("HTTP_ACCEPT_LANGUAGE", "") or ""

    weights = _parse_accept_language(header)
    if not weights:
        return _DEFAULT_LANGUAGE

    en_weight = weights.get("en", 0.0)
    vi_weight = weights.get("vi", 0.0)
    if en_weight > vi_weight:
        return "en"
    return _DEFAULT_LANGUAGE


def _parse_accept_language(header: str) -> dict[str, float]:
    """Parse Accept-Language into ``{primary_subtag: max_q}``.

    Only the primary subtag matters (``en-US`` collapses to ``en``). Invalid
    fragments are silently skipped — we never raise from a header parse.
    """

    weights: dict[str, float] = {}
    for raw in header.split(","):
        match = _TAG_RE.match(raw)
        if not match:
            continue
        tag = match.group(1).lower()
        try:
            q = float(match.group(2)) if match.group(2) is not None else 1.0
        except ValueError:
            q = 1.0
        if q <= 0:
            continue
        primary = tag.split("-", 1)[0]
        if primary not in _SUPPORTED:
            continue
        if q > weights.get(primary, -1.0):
            weights[primary] = q
    return weights
