from __future__ import annotations

from collections.abc import Iterable, Mapping


class ProviderUnavailableError(RuntimeError):
    pass


CONSENT_REQUIRED_PROVIDERS = frozenset({"chatcut_custom_voice", "voice_clone"})


def select_voice_provider(
    ordered_providers: Iterable[str],
    availability: Mapping[str, bool],
    *,
    voice_clone_consent: bool,
) -> str:
    attempted: list[str] = []
    for provider in ordered_providers:
        if provider in CONSENT_REQUIRED_PROVIDERS and not voice_clone_consent:
            attempted.append(f"{provider}:consent-required")
            continue
        if availability.get(provider, False):
            return provider
        attempted.append(f"{provider}:unavailable")
    detail = ", ".join(attempted) or "no providers configured"
    raise ProviderUnavailableError(f"no allowed voice provider is available ({detail})")
