"""Landing page for the ServeWise order desk prototype.

Everything on this page is real content about the build: the sample menu comes
from `servewise.menu`, prices and stock are the demo values, and the photographs
are local assets. There are no invented testimonials, customer counts, or
performance claims.
"""

from __future__ import annotations

import streamlit as st

from .menu import MENU, MENU_BY_NAME, MenuItem
from .ui import (
    MENU_META,
    apply_theme,
    display_name,
    esc,
    eyebrow,
    footer_html,
    icon,
    image_url,
    money,
    render_html,
    render_site_header,
    section_head,
    stock_state,
)


def _ticket() -> str:
    dosa = MENU_BY_NAME["masala dosa"]
    total = 2 * dosa.price_inr
    return f"""
<div class="sw-ticket" aria-label="Illustrative sample order ticket">
  <div class="sw-ticket-head">
    <div>
      <div class="sw-ticket-kicker">Sample ticket</div>
      <div class="sw-ticket-table">Table 04 · Evening service</div>
    </div>
    <span class="sw-status sw-status--done"><span class="sw-status-dot"></span>Complete</span>
  </div>
  <div class="sw-ticket-line">
    <div class="sw-ticket-thumb">
      <img src="{image_url('dosa.jpg')}" alt="" loading="eager">
    </div>
    <div>
      <div class="sw-ticket-name">Masala dosa × 2</div>
      <div class="sw-ticket-note">2 in sample stock · ₹{dosa.price_inr} each</div>
    </div>
    <div class="sw-ticket-amount">{money(total)}</div>
  </div>
  <div class="sw-ticket-status">{icon('check', 13)} Stock checked before the kitchen</div>
  <div class="sw-ticket-total">
    <span>Sample total</span>
    <strong>{money(total)}</strong>
  </div>
  <div class="sw-ticket-foot">Illustrative ticket using the demo menu. No real order is placed.</div>
</div>
"""


def _hero() -> str:
    return f"""
<section class="sw-hero">
  <div class="sw-hero-copy">
    {eyebrow("Conversational ordering for small restaurants")}
    <h1 class="sw-display">The order, heard <em>right</em> the first time.</h1>
    <p class="sw-lede">
      ServeWise turns a guest’s own words into a clear order — checking the menu,
      the stock, and the total before anything reaches the kitchen.
    </p>
    <div class="sw-actions">
      <a class="sw-btn sw-btn--primary" href="/Product_Demo">
        Place a sample order {icon("arrow-right", 15)}
      </a>
      <a class="sw-btn sw-btn--ghost" href="#how-it-works">
        See the service flow {icon("arrow-up-right", 14)}
      </a>
    </div>
    <div class="sw-meta">
      <span>Working classroom prototype</span>
      <span>Sample menu</span>
      <span>No real orders or payments</span>
    </div>
  </div>
  <div class="sw-hero-art">
    <div class="sw-frame-label">Illustrative sample service</div>
    <div class="sw-hero-frame">
      <img src="{image_url('hero-table.jpg')}" alt="A warmly lit restaurant table set with shared dishes" loading="eager" decoding="async">
    </div>
    {_ticket()}
  </div>
</section>
"""


def _principle() -> str:
    items = (
        "Natural-language intake",
        "Menu & stock rules",
        "LangGraph service flow",
        "Python-calculated bill",
    )
    return '<div class="sw-principle">' + "".join(
        f"<span>{esc(item)}</span>" for item in items
    ) + "</div>"


def _why() -> str:
    features = (
        (
            "01",
            "Reads the request",
            "A hosted language model turns everyday phrasing into a dish, a quantity, and one clear intent — even when the guest skips the number.",
            "Language model",
        ),
        (
            "02",
            "Checks before it confirms",
            "Deterministic rules match the menu, read sample stock, and offer the available quantity instead of guessing what the kitchen can do.",
            "Application rules",
        ),
        (
            "03",
            "Keeps the bill honest",
            "Quantity × the listed sample price. No hidden charge, no invented fee — just a total the guest can read before service closes.",
            "Python",
        ),
    )
    feature_html = "".join(
        f"""
        <li class="sw-feature">
          <div class="sw-feature-num">{esc(number)}</div>
          <div>
            <h3>{esc(title)}</h3>
            <p>{esc(copy)}</p>
            <span class="sw-feature-tag">{esc(tag)}</span>
          </div>
        </li>
        """
        for number, title, copy, tag in features
    )
    return f"""
<section class="sw-section" id="why-servewise">
  <div class="sw-why">
    <div>
      {eyebrow("Why ServeWise")}
      <h2 class="sw-quote">Most order mistakes live in the <em>handoff</em>.</h2>
      <p class="sw-why-copy">
        A guest says one thing. The counter hears another. The kitchen works from
        a third version. ServeWise makes the handoff visible: what was asked,
        what is available, and what it will cost.
      </p>
      <div class="sw-why-note">{icon("shield", 15)} AI for language. Python for the facts.</div>
    </div>
    <ol class="sw-feature-list">{feature_html}</ol>
  </div>
</section>
"""


def _menu_rows() -> str:
    rows = []
    for item in MENU:
        meta = MENU_META.get(item.name, {})
        label, tone = stock_state(item)
        sold = " is-sold" if item.stock == 0 else ""
        stock_class = "is-sold" if item.stock == 0 else ("is-low" if item.stock <= 2 else "")
        rows.append(
            f"""
        <div class="sw-board-row{sold}">
          <div class="sw-board-main">
            <div class="sw-board-name">{esc(display_name(item.name))}</div>
            <div class="sw-board-desc">{esc(item.description)}</div>
          </div>
          <div class="sw-board-side">
            <div class="sw-board-price">{money(item.price_inr)}</div>
            <div class="sw-board-stock {stock_class}">{esc(label)}</div>
          </div>
        </div>
        """
        )
    return "".join(rows)


def _menu_preview() -> str:
    dosa = MENU_BY_NAME["masala dosa"]
    dosa_label, _ = stock_state(dosa)
    return f"""
<section class="sw-section" id="menu-preview">
  {section_head(
      "The sample menu",
      "Five dishes, including the awkward cases.",
      "Real demo data with low stock and one sold-out item, so availability is visible rather than assumed.",
  )}
  <div class="sw-menu-split">
    <figure class="sw-menu-figure">
      <div class="sw-menu-photo">
        <img src="{image_url('dosa.jpg')}" alt="A crisp golden masala dosa beside chutneys" loading="eager" decoding="async">
      </div>
      <figcaption class="sw-menu-caption">
        <div>
          <div class="sw-menu-caption-name">Masala dosa</div>
          <div class="sw-menu-caption-note">{esc(dosa_label)} · Sample menu photography</div>
        </div>
        <div class="sw-menu-caption-price">{money(dosa.price_inr)}</div>
      </figcaption>
    </figure>
    <div class="sw-menu-board">
      <div class="sw-board-head">
        <span>Dish / sample stock</span>
        <span>Price in INR</span>
      </div>
      {_menu_rows()}
      <div class="sw-board-foot">
        <span>Stock is held in memory for this prototype and resets with the server.</span>
        <a class="sw-text-link" href="/Product_Demo">Open the interactive menu {icon("arrow-right", 13)}</a>
      </div>
    </div>
  </div>
</section>
"""


def _how_it_works() -> str:
    steps = (
        ("01", "Listen", "A guest asks in their own words, with or without a quantity."),
        ("02", "Interpret", "A hosted language model returns one typed intent: dish, quantity, and next action."),
        ("03", "Check", "LangGraph runs menu matching, stock limits, kitchen retries, and serving retries."),
        ("04", "Settle", "The receipt is quantity × the listed price, calculated in Python."),
    )
    flow = "".join(
        f"""
        <div class="sw-flow-step">
          <div class="sw-flow-num">{esc(number)}</div>
          <h3>{esc(title)}</h3>
          <p>{esc(copy)}</p>
        </div>
        """
        for number, title, copy in steps
    )
    return f"""
<section class="sw-section" id="how-it-works">
  <div class="sw-dark-band">
    <div class="sw-dark-head">
      <div>
        {eyebrow("Behind the counter", light=True)}
        <h2 class="sw-h2">A guest sentence. A predictable service flow.</h2>
      </div>
      <p class="sw-sec-copy">
        The model never decides what is in stock, what the bill is, or whether to
        retry. Python does that — and the interface shows the state at every step.
      </p>
    </div>
    <div class="sw-flow">{flow}</div>
    <div class="sw-flow-foot">
      <span>One dish per session · Kitchen and serving are simulated</span>
      <span>AI handles language. <strong>Python handles the facts.</strong></span>
    </div>
  </div>
</section>
"""


def _boundaries() -> str:
    works = (
        "Natural-language order intake through Groq",
        "Menu and sample-stock validation in Python",
        "Partial availability and sold-out handling",
        "Simulated kitchen and serving retries",
        "A calculated sample bill with no invented fees",
    )
    limits = (
        "No connection to a real restaurant, POS, or shared inventory",
        "No payment, reservation, or delivery handling",
        "One dish per session, not a multi-item cart",
        "Stock is not persisted between sessions",
        "The live AI flow needs a Groq API key; without one, the demo stays in preview mode",
    )
    works_html = "".join(
        f"<li>{icon('check', 14)}<span>{esc(item)}</span></li>" for item in works
    )
    limits_html = "".join(
        f"<li>{icon('x', 14)}<span>{esc(item)}</span></li>" for item in limits
    )
    return f"""
<section class="sw-section" id="boundaries">
  {section_head(
      "The honest version",
      "A useful prototype, with visible edges.",
      "The demo is deliberately narrow. Keeping the boundaries visible is part of the product, not a footnote.",
  )}
  <div class="sw-boundaries">
    <div class="sw-boundary">
      <div class="sw-boundary-label">{icon("check", 13)} What works in this build</div>
      <h3>Enough to test the whole handoff.</h3>
      <ul>{works_html}</ul>
    </div>
    <div class="sw-boundary sw-boundary--limits">
      <div class="sw-boundary-label">{icon("x", 13)} What it does not claim</div>
      <h3>No real service behind the screen.</h3>
      <ul>{limits_html}</ul>
    </div>
  </div>
  <div class="sw-callout" style="margin-top:2rem">
    {icon("lock", 16)}
    <span><strong>Preview mode is a real state.</strong>
    Without a Groq key the order desk does not invent an AI reply. It keeps the
    menu, draft, and receipt layout available and explains what is missing.</span>
  </div>
</section>
"""


def _final_cta() -> str:
    return f"""
<section class="sw-section sw-section--tight">
  <div class="sw-cta">
    <div class="sw-cta-photo">
      <img src="{image_url('kitchen.jpg')}" alt="A restaurant kitchen team at work during service" loading="eager" decoding="async">
    </div>
    <div class="sw-cta-body">
      {eyebrow("A calmer counter")}
      <h2 class="sw-h2">Take the next order with more certainty.</h2>
      <p class="sw-cta-copy">
        Explore the sample service flow. Choose a dish, watch the checks, and
        read the receipt a guest would see.
      </p>
      <div class="sw-actions" style="margin-top:0">
        <a class="sw-btn sw-btn--light" href="/Product_Demo">
          Try the order desk {icon("arrow-right", 15)}
        </a>
        <a class="sw-btn sw-btn--outline-light" href="#menu-preview">Review the menu</a>
      </div>
      <p class="sw-cta-fine">No account. No payment. No real order.</p>
    </div>
  </div>
</section>
"""


def landing_html() -> str:
    return f"""
<div class="sw-page">
  {_hero()}
  {_principle()}
  {_why()}
  {_menu_preview()}
  {_how_it_works()}
  {_boundaries()}
  {_final_cta()}
  {footer_html()}
</div>
"""


def render_landing() -> None:
    apply_theme()
    render_site_header("home")
    render_html(landing_html(), unsafe_allow_html=True)
