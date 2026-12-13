"""Generación de Material de Repaso con IA."""

from __future__ import annotations

MIN_FRAGMENT = 6


def sanitize_error_message(msg: str, api_key: str | None) -> str:
    """Elimina la clave o fragmentos suyos de un mensaje de error."""

    text = msg or ""
    key = (api_key or "").strip()
    if not key:
        return text
    if key in text:
        text = text.replace(key, "[clave protegida]")
    if len(key) >= MIN_FRAGMENT:
        for index in range(len(key) - MIN_FRAGMENT + 1):
            window = key[index : index + MIN_FRAGMENT]
            if window and window in text:
                text = text.replace(window, "")
    return text
