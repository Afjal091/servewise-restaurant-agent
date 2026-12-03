"""Shared visual system for the ServeWise prototype.

The direction is editorial hospitality rather than a generic SaaS dashboard:
deep forest ink, warm paper, terracotta accents, a display serif for the big
statements and a clean sans for the working interface.
"""

from __future__ import annotations

import html
import textwrap
from pathlib import Path
from typing import Iterable

import streamlit as st

from .menu import MENU, MenuItem


# ---------------------------------------------------------------------------
# Identity and content metadata
# ---------------------------------------------------------------------------

MENU_META: dict[str, dict[str, str]] = {
    "paneer butter masala": {
        "image": "paneer-alt.jpg",
        "alt": "Paneer butter masala in a dark bowl under soft light",
        "diet": "Vegetarian",
        "note": "Mild tomato & butter",
    },
    "chicken burger": {
        "image": "burger.jpg",
        "alt": "A stacked chicken burger on a warm-toned background",
        "diet": "Chicken",
        "note": "Grilled patty & lettuce",
    },
    "vegetable biryani": {
        "image": "biryani.jpg",
        "alt": "A bowl of vegetable biryani with herbs and spice",
        "diet": "Vegetarian",
        "note": "Spiced rice & vegetables",
    },
    "masala dosa": {
        "image": "dosa.jpg",
        "alt": "A crisp golden masala dosa beside chutneys",
        "diet": "Vegetarian",
        "note": "Crisp dosa & potato masala",
    },
    "white sauce pasta": {
        "image": "pasta.jpg",
        "alt": "A bowl of creamy white sauce pasta",
        "diet": "Vegetarian",
        "note": "Creamy & sold out today",
    },
}

CATEGORY_OPTIONS = ("All dishes", "Vegetarian", "Chicken", "Sold out")

STATUS_LABELS = {
    "new": "Ready for an order",
    "awaiting_customer": "Waiting for your choice",
    "checking_order": "Checking availability",
    "confirmed": "Order confirmed",
    "cook_retry": "Kitchen retry",
    "ready": "Ready to serve",
    "serve_retry": "Serving retry",
    "complete": "Order complete",
    "cancelled": "Session closed",
}

STATUS_TONES = {
    "new": "idle",
    "awaiting_customer": "attention",
    "checking_order": "active",
    "confirmed": "active",
    "cook_retry": "retry",
    "ready": "active",
    "serve_retry": "retry",
    "complete": "done",
    "cancelled": "closed",
}

STATUS_HINTS = {
    "new": "Choose from the sample menu and send an order when you are ready.",
    "awaiting_customer": "Pick an available quantity, or choose another dish.",
    "checking_order": "Menu match and sample stock are being checked in Python.",
    "confirmed": "The order is confirmed and moving through the simulated kitchen.",
    "cook_retry": "The kitchen hit a planned demo failure and is retrying.",
    "ready": "The dish is prepared. The next step is a simulated serving handoff.",
    "serve_retry": "A simulated serving failure triggered a remake and retry.",
    "complete": "The bill above is quantity × the listed sample price.",
    "cancelled": "This sample session ended. Reset it to try another service path.",
}

PROGRESS_LABELS = ("Request", "Availability", "Kitchen", "Serving")

# The status-to-step map is intentionally explicit rather than inferred from
# copy, so the visual progress rail can never get ahead of the workflow.
STATUS_STEPS = {
    "new": 0,
    "awaiting_customer": 1,
    "checking_order": 1,
    "confirmed": 2,
    "cook_retry": 2,
    "ready": 3,
    "serve_retry": 3,
    "complete": 4,
    "cancelled": 4,
}

SCENARIOS = (
    "Normal service",
    "One kitchen retry",
    "One serving retry",
    "Kitchen and serving recovery",
    "Retry-limit failure",
    "Cooking failure",
)

PAGE_NAMES = {
    "home": "ServeWise",
    "demo": "ServeWise | Order desk",
}

NAV_LINKS = {
    "home": (
        ("Menu", "#menu-preview"),
        ("How it works", "#how-it-works"),
        ("Boundaries", "#boundaries"),
    ),
    "demo": (
        ("Menu", "#menu"),
        ("Conversation", "#conversation"),
        ("Bill", "#ticket"),
    ),
}


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------

def money(value: int | float) -> str:
    return f"₹{int(value):,}"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def clean_html(markup: str) -> str:
    """Remove source indentation so Markdown never treats HTML as code blocks."""
    dedented = textwrap.dedent(markup)
    return "\n".join(line.lstrip() for line in dedented.splitlines())


def render_html(markup: str, **kwargs) -> None:
    kwargs.pop("unsafe_allow_html", None)
    st.markdown(clean_html(markup), unsafe_allow_html=True, **kwargs)


def image_url(filename: str) -> str:
    return f"/app/static/{filename}"


def display_name(name: str) -> str:
    return name.title()


def stock_state(item: MenuItem) -> tuple[str, str]:
    """Return a human label and a visual tone for sample stock."""
    if item.stock == 0:
        return "Sold out", "sold"
    if item.stock <= 2:
        return f"Only {item.stock} left", "low"
    return f"{item.stock} available", "ok"


_ICONS = {
    "arrow-right": '<path d="M4.5 12h14M13 6.5l5.5 5.5L13 17.5"/>',
    "arrow-left": '<path d="M19.5 12h-14M11 6.5 5.5 12l5.5 5.5"/>',
    "arrow-up-right": '<path d="M6.5 17.5 17.5 6.5M8.5 6.5h9v9"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 6.8"/>',
    "x": '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
    "chevron-down": '<path d="m6.5 9.5 5.5 5 5.5-5"/>',
    "chat": '<path d="M20.5 11.5a8.2 8.2 0 0 1-9 8.2L5 21l1.4-5.8a8.3 8.3 0 1 1 14.1-3.7Z"/><path d="M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01"/>',
    "receipt": '<path d="M6.5 3.5h11v17l-2.2-1.5-2.2 1.5-2.2-1.5L8.7 20.5 6.5 19V3.5Z"/><path d="M9.5 8h5M9.5 11.5h5M9.5 15h3"/>',
    "shield": '<path d="M12 3.5 19 6v5.4c0 4.2-2.7 7.5-7 9.1-4.3-1.6-7-4.9-7-9.1V6l7-2.5Z"/><path d="m9 12 2 2 4-4"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "leaf": '<path d="M20 4C11 4.5 5.5 8 5.5 14.5c0 2.5 1.8 4.5 4.5 4.5C16 19 19.5 12 20 4Z"/><path d="M4 21c2-6 6-9.5 11-12"/>',
    "bag": '<path d="M5 8.5h14l-1 12H6L5 8.5Z"/><path d="M9 8.5V7a3 3 0 0 1 6 0v1.5"/>',
    "knife": '<path d="M4.5 19.5 19 5l-2-2-9.5 9.5-3 7Z"/><path d="m10 9 3 3"/>',
    "users": '<circle cx="9" cy="8.5" r="3"/><path d="M3.5 20c.4-3.4 2.4-5.5 5.5-5.5s5.1 2.1 5.5 5.5"/><path d="M16 5.8a2.7 2.7 0 0 1 0 5.2M17.5 20c-.2-2.3-1-4-2.5-5"/>',
    "spark": '<path d="M12 3v5M12 16v5M3 12h5M16 12h5M6 6l3 3M15 15l3 3M18 6l-3 3M9 15l-3 3"/>',
    "lock": '<rect x="5.5" y="10.5" width="13" height="10" rx="1.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
}


def icon(name: str, size: int = 18, cls: str = "") -> str:
    body = _ICONS.get(name, _ICONS["arrow-right"])
    classes = f"sw-icon {cls}".strip()
    return (
        f'<svg class="{classes}" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true" focusable="false">{body}</svg>'
    )


def status_pill(status: str, compact: bool = False) -> str:
    label = STATUS_LABELS.get(status, status.replace("_", " ").title())
    tone = STATUS_TONES.get(status, "idle")
    compact_class = " sw-status--compact" if compact else ""
    return (
        f'<span class="sw-status sw-status--{tone}{compact_class}">'
        f'<span class="sw-status-dot" aria-hidden="true"></span>{esc(label)}</span>'
    )


def eyebrow(text: str, light: bool = False) -> str:
    cls = "sw-kicker sw-kicker--light" if light else "sw-kicker"
    return f'<div class="{cls}">{esc(text)}</div>'


def photo(filename: str, alt: str, cls: str = "", loading: str = "lazy") -> str:
    return (
        f'<img class="{cls}" src="{image_url(filename)}" alt="{esc(alt)}" '
        f'loading="{loading}" decoding="async">'
    )


def section_head(kicker: str, title: str, copy: str = "", light: bool = False) -> str:
    copy_html = f'<p class="sw-sec-copy">{esc(copy)}</p>' if copy else ""
    return (
        f'<div class="sw-sec-head">'
        f'<div>{eyebrow(kicker, light=light)}<h2 class="sw-h2">{title}</h2></div>'
        f'{copy_html}</div>'
    )


def footer_html() -> str:
    return f"""
<footer class="sw-site-footer">
  <div class="sw-footer-brand">
    <a class="sw-brand" href="/" aria-label="ServeWise home">
      <span class="sw-mark" aria-hidden="true">S</span>
      <span class="sw-wordmark">ServeWise</span>
    </a>
    <p>Conversational order clarity for small restaurant teams.</p>
  </div>
  <div class="sw-footer-col">
    <div class="sw-footer-label">Explore</div>
    <a href="/Product_Demo">Order desk</a>
    <a href="/#how-it-works">Service flow</a>
    <a href="/#boundaries">Honest boundaries</a>
  </div>
  <div class="sw-footer-col">
    <div class="sw-footer-label">Built with</div>
    <span>Streamlit</span>
    <span>LangGraph</span>
    <span>Groq</span>
  </div>
  <div class="sw-footer-base">
    <span>A classroom prototype · Sample data · No real orders or payments</span>
    <span>Food photography from <a href="https://www.pexels.com" target="_blank" rel="noreferrer">Pexels</a></span>
  </div>
</footer>
"""


def progress_html(status: str) -> str:
    """Compact four-stage rail for the order ticket."""
    if status == "cancelled":
        return (
            '<div class="sw-progress sw-progress--closed" role="status">'
            f'<div class="sw-progress-closed">{icon("x", 14)}'
            '<span>Session ended before service completed</span></div></div>'
        )

    reached = STATUS_STEPS.get(status, 0)
    items = []
    for index, label in enumerate(PROGRESS_LABELS):
        classes = ["sw-progress-step"]
        state = ""
        if status == "complete" or index < reached:
            classes.append("is-done")
        elif index == reached:
            classes.append("is-current")
            state = ' aria-current="step"'
        if status in ("cook_retry", "serve_retry") and index == max(0, reached - 1):
            classes.append("is-retry")
        mark = icon("check", 9) if (status == "complete" or index < reached) else ""
        items.append(
            f'<div class="{" ".join(classes)}"{state}>'
            f'<span class="sw-progress-dot">{mark}</span>'
            f'<span class="sw-progress-label">{esc(label)}</span></div>'
        )
    return f'<div class="sw-progress" role="list" aria-label="Order progress">{"".join(items)}</div>'


def menu_categories(item: MenuItem) -> Iterable[str]:
    meta = MENU_META.get(item.name, {})
    labels = ["All dishes"]
    if meta.get("diet") == "Vegetarian":
        labels.append("Vegetarian")
    if meta.get("diet") == "Chicken":
        labels.append("Chicken")
    if item.stock == 0:
        labels.append("Sold out")
    return labels


def filtered_menu(category: str) -> tuple[MenuItem, ...]:
    if category == "All dishes":
        return MENU
    if category == "Sold out":
        return tuple(item for item in MENU if item.stock == 0)
    return tuple(
        item
        for item in MENU
        if MENU_META.get(item.name, {}).get("diet", "") == category
    )


def render_site_header(active: str = "home") -> None:
    links = "".join(
        f'<a href="{href}">{esc(label)}</a>' for label, href in NAV_LINKS.get(active, ())
    )
    if active == "demo":
        cta = (
            f'<a class="sw-nav-cta sw-nav-cta--ghost" href="/">'
            f'{icon("arrow-left", 14)}<span>Overview</span></a>'
        )
    else:
        cta = (
            f'<a class="sw-nav-cta" href="/Product_Demo">'
            f'<span>Try the demo</span>{icon("arrow-up-right", 14)}</a>'
        )
    render_html(
        f"""
<header class="sw-nav-shell">
  <nav class="sw-nav" aria-label="Primary navigation">
    <a class="sw-brand" href="/" aria-label="ServeWise home">
      <span class="sw-mark" aria-hidden="true">S</span>
      <span class="sw-wordmark">ServeWise</span>
    </a>
    <div class="sw-nav-links">{links}</div>
    {cta}
  </nav>
</header>
"""
    )


# ---------------------------------------------------------------------------
# Visual system
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Theme loading
# ---------------------------------------------------------------------------

_THEME_DIR = Path(__file__).resolve().parent
_THEME_FILES = ("theme-base.css", "theme-landing.css", "theme-product.css")


def _theme_css() -> str:
    parts: list[str] = []
    for filename in _THEME_FILES:
        path = _THEME_DIR / filename
        if path.exists():
            parts.append(path.read_text(encoding="utf-8"))
    return "\n".join(parts)


def apply_theme() -> None:
    st.markdown(f"<style>{_theme_css()}</style>", unsafe_allow_html=True)
