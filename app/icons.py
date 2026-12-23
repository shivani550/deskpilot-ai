"""DeskPilot's local visual assets. No network calls or emoji dependencies."""

from pathlib import Path

# Only trusted, predefined paths are interpolated into SVG.
_PATHS = {
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18m-12 5h2m3 0h2m-7 3h2"/>',
    "laptop": '<rect x="4" y="4" width="16" height="12" rx="2"/><path d="M2 20h20l-2-4H4z"/>',
    "book": '<path d="M12 6a8 8 0 0 0-9-2v15a8 8 0 0 1 9 2 8 8 0 0 1 9-2V4a8 8 0 0 0-9 2zm0 0v15"/>',
    "lock": '<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 1 1 8 0v3m-4 5v2"/>',
    "shield": '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11z"/><path d="m9 12 2 2 4-4"/>',
    "mic": '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2m-7 9v3m-3 0h6"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a8 8 0 0 1 16 0v2"/>',
    "chevron": '<path d="m9 18 6-6-6-6"/>',
    "chat": '<path d="M21 11.5a8.5 8.5 0 0 1-8.5 8.5H4l2-4a8.5 8.5 0 1 1 15-4.5Z"/><path d="M9 12h6"/>',
    "arrow": '<path d="M4 12h15m-6-6 6 6-6 6"/>',
    "volume": '<path d="M3 9v6h4l5 4V5L7 9H3zm13 0a4 4 0 0 1 0 6m2-9a8 8 0 0 1 0 12"/>',
}

# Native Material Symbols for actual interactive Streamlit widgets.
_WIDGET_ICONS = {
    "calendar": "calendar_month",
    "laptop": "laptop_chromebook",
    "book": "menu_book",
    "lock": "lock",
    "shield": "verified_user",
    "mic": "mic",
    "user": "person",
    "chat": "chat_bubble_outline",
    "plus": "add",
    "logout": "logout",
    "arrow": "arrow_forward",
    "volume": "volume_up",
    "send": "send",
    "refresh": "refresh",
    "department": "apartment",
}


def icon(name: str, size: int = 22) -> str:
    """Return a decorative, consistent stroke SVG for trusted UI markup."""
    return (
        f'<svg width="{int(size)}" height="{int(size)}" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round" '
        'aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg">'
        f'{_PATHS[name]}</svg>'
    )


def widget_icon(name: str) -> str:
    """Convert an icon name into Streamlit's native Material symbol syntax."""
    return f":material/{_WIDGET_ICONS[name]}:"


def logo() -> str:
    """Read our original Forward brand mark from the adjacent SVG file."""
    return Path(__file__).with_name("logo.svg").read_text(encoding="utf-8")


def brand_lockup() -> str:
    """HTML for the logo and wordmark (contains no user-controlled content)."""
    return (
        f'<div class="dp-brand"><div class="dp-brand-mark">{logo()}</div>'
        '<div class="dp-wordmark">DeskPilot<span> AI</span>'
        '<small>Employee workspace</small></div></div>'
    )
