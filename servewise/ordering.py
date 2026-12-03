"""Interactive order desk for the ServeWise prototype.

The page deliberately separates three things:

* the menu and draft composer, which use the real sample menu and Python totals;
* the conversation, which calls the existing LangGraph workflow; and
* the ticket, which reads state and billing directly from that workflow.

When no Groq key is configured the page stays honest: menu browsing and the
draft receipt work, but live order submission is disabled and explained.
"""

from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from .agent import build_graph, initial_state
from .menu import MENU, MENU_BY_NAME, MenuItem
from .ui import (
    CATEGORY_OPTIONS,
    MENU_META,
    SCENARIOS,
    STATUS_HINTS,
    STATUS_LABELS,
    apply_theme,
    display_name,
    esc,
    eyebrow,
    filtered_menu,
    icon,
    image_url,
    money,
    progress_html,
    render_html,
    render_site_header,
    status_pill,
    stock_state,
)


# ---------------------------------------------------------------------------
# Session helpers
# ---------------------------------------------------------------------------

def _reset_session(scenario: str | None = None) -> None:
    scenario = scenario or st.session_state.get("scenario", SCENARIOS[0])
    st.session_state.scenario = scenario
    st.session_state.workflow_state = initial_state(scenario)
    st.session_state.graph = None
    st.session_state.draft_dish = None
    st.session_state.last_error = None
    st.session_state.pop("draft_qty", None)


def _reset_order() -> None:
    _reset_session(st.session_state.get("scenario_choice", st.session_state.get("scenario")))


def _scenario_changed() -> None:
    _reset_session(st.session_state.scenario_choice)


def _select_dish(name: str) -> None:
    st.session_state.draft_dish = name
    st.session_state.draft_qty = 1
    st.session_state.last_error = None


def _ensure_state() -> None:
    if "workflow_state" not in st.session_state:
        _reset_session(SCENARIOS[0])
    if "scenario_choice" not in st.session_state:
        st.session_state.scenario_choice = st.session_state.get("scenario", SCENARIOS[0])
    st.session_state.setdefault("graph", None)
    st.session_state.setdefault("draft_dish", None)
    st.session_state.setdefault("last_error", None)


def _api_available() -> bool:
    return bool(os.getenv("GROQ_API_KEY"))


def _invoke_order(prompt: str) -> None:
    """Run the unchanged LangGraph workflow with the new customer message."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        st.session_state.last_error = (
            "Live AI ordering is unavailable because GROQ_API_KEY is not configured. "
            "Menu selection and draft totals still work in preview mode."
        )
        return

    try:
        if st.session_state.graph is None:
            model = ChatGroq(
                model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
                api_key=api_key,
                temperature=0,
            )
            st.session_state.graph = build_graph(model)

        previous = st.session_state.workflow_state
        result = st.session_state.graph.invoke(
            {**previous, "messages": [*previous["messages"], {"role": "user", "content": prompt}]}
        )
        st.session_state.workflow_state = result
        st.session_state.draft_dish = None
        st.session_state.last_error = None
    except Exception as exc:  # Keep provider failures visible instead of faking a reply.
        st.session_state.last_error = (
            f"The order could not be processed ({type(exc).__name__}). "
            "Check the Groq API key and configured model, then try again."
        )


def _submit_from_draft() -> None:
    dish = st.session_state.draft_dish
    if not dish:
        return
    quantity = int(st.session_state.get("draft_qty", 1))
    with st.spinner("Reading the order and checking sample stock…"):
        _invoke_order(f"I'd like {quantity} × {dish}.")
    st.rerun()


def _submit_partial_accept() -> None:
    with st.spinner("Sending the available quantity to the kitchen…"):
        _invoke_order("Yes, please send the available quantity.")
    st.rerun()


# ---------------------------------------------------------------------------
# Chrome and controls
# ---------------------------------------------------------------------------

def _demo_controls() -> None:
    render_html(
        '<div class="sw-panel-kicker">Walkthrough settings</div>'
        '<div class="sw-popover-title">Demo controls</div>',
        unsafe_allow_html=True,
    )
    st.selectbox(
        "Service scenario",
        SCENARIOS,
        key="scenario_choice",
        on_change=_scenario_changed,
        help="The selected failure plan is applied to the next sample order.",
    )
    st.caption("Changing the scenario resets the current order. The workflow limits and paths stay deterministic.")
    st.button("Reset sample order", on_click=_reset_order, use_container_width=True)
    render_html(
        '<div class="sw-popover-foot">AI reads the request. Python checks the menu, sample stock, '
        "retry limits, and the bill.</div>",
        unsafe_allow_html=True,
    )


def _utility_bar() -> None:
    with st.container(key="product-utility"):
        left, right = st.columns([4, 1], vertical_alignment="center")
        with left:
            render_html(
                '<div class="sw-utility-copy">Interactive prototype · sample data only</div>',
                unsafe_allow_html=True,
            )
        with right:
            with st.container(key="demo-controls"):
                with st.popover("Demo controls"):
                    _demo_controls()


def _hero() -> str:
    notes = (
        ("01", "Partial availability", "Ask for more than the two dosas in sample stock."),
        ("02", "Retry paths", "Choose a scenario under Demo controls."),
        ("03", "Sold-out handling", "The white sauce pasta is intentionally unavailable."),
    )
    notes_html = "".join(
        f"""
        <div class="sw-hero-note">
          <div class="sw-hero-note-num">{esc(number)}</div>
          <div><strong>{esc(title)}</strong><span>{esc(copy)}</span></div>
        </div>
        """
        for number, title, copy in notes
    )
    return f"""
<section class="sw-product-hero">
  <div>
    {eyebrow("The order desk · interactive prototype")}
    <h1 class="sw-product-title">One clear order, from <em>first word</em> to final total.</h1>
    <p class="sw-product-lede">
      Pick from the sample menu or write naturally in the conversation. The
      assistant reads the request; Python checks the menu, sample stock, and bill.
    </p>
    <div class="sw-chip-row">
      <span class="sw-chip">{icon("bag", 12)} 5 sample dishes</span>
      <span class="sw-chip">{icon("receipt", 12)} One dish per session</span>
      <span class="sw-chip">{icon("shield", 12)} No real orders or payments</span>
    </div>
  </div>
  <aside class="sw-hero-notes" aria-label="What you can test">
    <div class="sw-hero-notes-label">What you can test</div>
    {notes_html}
  </aside>
</section>
"""


def _preview_banner() -> str:
    return f"""
<div class="sw-preview-banner" role="note">
  <div class="sw-preview-icon">{icon("lock", 14)}</div>
  <div class="sw-preview-copy">
    <strong>Preview mode — live AI ordering is paused.</strong>
    Add <code>GROQ_API_KEY</code> to <code>.env</code> and restart Streamlit to submit
    an order. Menu selection, draft totals, and the ticket remain available, but
    the page will not invent an assistant reply.
  </div>
</div>
"""


def _dish_card(item: MenuItem, selected: bool, editable: bool) -> None:
    meta = MENU_META.get(item.name, {})
    label, tone = stock_state(item)
    sold = item.stock == 0
    classes = "sw-dish"
    if selected:
        classes += " is-selected"
    if sold:
        classes += " is-soldout"
    button_label = "Selected" if selected else ("Sold out" if sold else "Select")
    with st.container(key=f"dishcard-{item.name.replace(' ', '-')}"):
        render_html(
            f"""
<div class="{classes}">
  <div class="sw-dish-media">
    <img src="{image_url(meta.get('image', 'table-spread.jpg'))}" alt="{esc(meta.get('alt', item.name))}" loading="eager" decoding="async">
    <span class="sw-dish-tag">{esc(meta.get('diet', 'Sample dish'))}</span>
    <span class="sw-stock sw-stock--{tone}">{esc(label)}</span>
  </div>
  <div class="sw-dish-body">
    <div class="sw-dish-name">{esc(display_name(item.name))}</div>
    <div class="sw-dish-desc">{esc(item.description)}</div>
    <div class="sw-dish-foot">
      <span class="sw-dish-price">{money(item.price_inr)}</span>
      <span class="sw-dish-unit">per plate</span>
    </div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
        st.button(
            button_label,
            key=f"select-{item.name.replace(' ', '-')}",
            on_click=None if (selected or sold or not editable) else _select_dish,
            args=(item.name,) if not (selected or sold or not editable) else None,
            disabled=selected or sold or not editable,
            type="secondary",
            use_container_width=True,
        )


def _menu_section(status: str) -> None:
    editable = status not in ("complete", "cancelled")
    render_html(
        '<div class="sw-anchor" id="menu" aria-hidden="true"></div>',
        unsafe_allow_html=True,
    )
    with st.container(key="menu-toolbar"):
        title_col, filter_col = st.columns([1.6, 1], gap="medium", vertical_alignment="bottom")
        with title_col:
            render_html(
                f"""
<div class="sw-menu-title-wrap">
  {eyebrow("Step one · choose a dish")}
  <h2 class="sw-menu-title">From the sample menu.</h2>
  <p class="sw-menu-sub">Sample stock and prices are read directly from the demo menu file.</p>
</div>
""",
                unsafe_allow_html=True,
            )
        with filter_col:
            with st.container(key="menu-filter"):
                category = st.segmented_control(
                    "Filter the sample menu",
                    CATEGORY_OPTIONS,
                    default="All dishes",
                    key="menu-category",
                    label_visibility="collapsed",
                )
    category = category or "All dishes"
    visible = filtered_menu(category)
    if not visible:
        render_html(
            '<div class="sw-menu-empty">No sample dishes in this filter.</div>',
            unsafe_allow_html=True,
        )
        return

    with st.container(key="menu-grid"):
        columns = st.columns(5, gap="small")
        for column, item in zip(columns, visible):
            with column:
                _dish_card(
                    item,
                    selected=st.session_state.draft_dish == item.name,
                    editable=editable,
                )
    render_html(
        '<div class="sw-menu-footnote">Stock is fictional, held in memory, and resets with the server. '
        "The pasta is deliberately sold out so the unavailable path is visible.</div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Conversation and ticket
# ---------------------------------------------------------------------------

def _message_html(message) -> str:
    is_user = getattr(message, "type", "") == "human"
    avatar = "avatar-guest.png" if is_user else "avatar-house.png"
    label = "Guest" if is_user else "ServeWise order desk"
    role = "user" if is_user else "assistant"
    text = esc(str(message.content))
    return f"""
<div class="sw-msg sw-msg--{role}">
  <div class="sw-msg-avatar"><img src="{image_url(avatar)}" alt="" loading="lazy"></div>
  <div>
    <div class="sw-msg-meta">{esc(label)}</div>
    <div class="sw-msg-text">{text}</div>
  </div>
</div>
"""


def _conversation(current: dict, api_available: bool) -> None:
    status = current["status"]
    editable = status not in ("complete", "cancelled")
    messages = current["messages"]
    thread = "".join(_message_html(message) for message in messages)
    if not messages:
        empty = f"""
<div class="sw-chat-empty">
  <div class="sw-empty-mark" aria-hidden="true">“</div>
  <div class="sw-empty-title">What can I get you?</div>
  <p class="sw-empty-copy">
    Choose a dish from the menu above, or write the order yourself. The assistant
    understands a dish and quantity in plain language.
  </p>
  <div class="sw-example-prompts" aria-label="Example order requests">
    <span>“Two masala dosas”</span>
    <span>“Five burgers”</span>
    <span>“One vegetable biryani”</span>
  </div>
</div>
"""
    else:
        empty = ""

    error = ""
    if st.session_state.get("last_error"):
        error = f"""
<div class="sw-error-card" role="alert">
  {icon("x", 15)}
  <span><strong>That order did not go through.</strong>{esc(st.session_state.last_error)}</span>
</div>
"""

    thread_class = "sw-chat-thread" if messages else "sw-chat-thread sw-chat-thread--empty"
    render_html(
        f"""
<div class="sw-anchor" id="conversation" aria-hidden="true"></div>
<div class="sw-panel-head">
  <div>
    <div class="sw-panel-kicker">Conversation</div>
    <h2 class="sw-panel-title">The order desk</h2>
    <p class="sw-panel-sub">Natural language in. A checked order out.</p>
  </div>
  {status_pill(status)}
</div>
<div class="{thread_class}" role="log" aria-live="polite" aria-label="Order conversation">{thread}{empty}</div>
{error}
""",
        unsafe_allow_html=True,
    )

    if editable:
        placeholder = (
            "Write a dish and quantity, e.g. two masala dosas"
            if api_available
            else "Connect GROQ_API_KEY to send a live order"
        )
        prompt = st.chat_input(placeholder, disabled=not api_available, key="order-chat")
        if prompt:
            with st.spinner("Reading the order and checking sample stock…"):
                _invoke_order(prompt)
            st.rerun()
        render_html(
            '<div class="sw-chat-foot">One dish per session · The language model extracts intent; '
            "Python handles stock, retries, and the bill.</div>",
            unsafe_allow_html=True,
        )
    else:
        label = "Served" if status == "complete" else "Session closed"
        text = (
            "This sample order is complete. Start a new order from the ticket."
            if status == "complete"
            else "This sample session ended. Reset it from the ticket to try another service path."
        )
        render_html(
            f'<div class="sw-conversation-closed">{icon("check" if status == "complete" else "x", 15)}'
            f"<span><strong>{label}.</strong> {esc(text)}</span></div>",
            unsafe_allow_html=True,
        )


def _draft_section(current: dict, api_available: bool) -> None:
    status = current["status"]
    if status in ("complete", "cancelled"):
        st.button(
            "Start a new sample order",
            key="reset-after-close",
            on_click=_reset_order,
            use_container_width=True,
            type="primary",
        )
        return

    dish = st.session_state.get("draft_dish")
    if not dish:
        return

    item = MENU_BY_NAME.get(dish)
    if item is None:
        return
    meta = MENU_META.get(item.name, {})
    render_html(
        f"""
<div class="sw-draft">
  <div class="sw-draft-head"><span class="sw-draft-label">Build a draft</span><span class="sw-draft-state">Not sent</span></div>
  <div class="sw-draft-card">
    <div class="sw-line-thumb"><img src="{image_url(meta.get('image', 'table-spread.jpg'))}" alt="" loading="eager"></div>
    <div>
      <div class="sw-draft-name">{esc(display_name(item.name))}</div>
      <div class="sw-draft-note">{money(item.price_inr)} each · {esc(stock_state(item)[0])}</div>
    </div>
    <div class="sw-draft-price">{money(item.price_inr)}</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
    quantity = st.number_input(
        "Quantity",
        min_value=1,
        max_value=10,
        value=1,
        step=1,
        key="draft_qty",
    )
    draft_total = int(quantity) * item.price_inr
    over_stock = int(quantity) > item.stock
    stock_note = (
        f'<div class="sw-callout sw-callout--warning" style="margin-top:.55rem">'
        f'{icon("clock", 14)}<span>Only {item.stock} in sample stock. Sending this draft may prompt a smaller-quantity offer.</span></div>'
        if over_stock
        else ""
    )
    render_html(
        f"""
<div class="sw-draft-line"><span>Quantity × unit price</span><span>{int(quantity)} × {money(item.price_inr)}</span></div>
<div class="sw-bill-total"><span>Draft total</span><strong>{money(draft_total)}</strong></div>
{stock_note}
""",
        unsafe_allow_html=True,
    )
    if st.button(
        "Send to order desk",
        key="send-draft",
        type="primary",
        use_container_width=True,
        disabled=not api_available,
        help=None if api_available else "Add GROQ_API_KEY to .env and restart Streamlit to submit a live order.",
    ):
        _submit_from_draft()
    if not api_available:
        render_html(
            '<div class="sw-draft-good" style="color:var(--sw-warning)">Connect a Groq key to send this draft. '
            "The menu, draft, and total stay fully local.</div>",
            unsafe_allow_html=True,
        )


def _ticket(current: dict, api_available: bool) -> None:
    order = current["order"]
    status = current["status"]
    dish = order.get("dish_name", "")
    quantity = int(order.get("quantity", 0) or 0)
    unit_price = int(order.get("unit_price_inr", 0) or 0)
    available = int(order.get("available_quantity", 0) or 0)
    total = quantity * unit_price
    item = MENU_BY_NAME.get(dish)
    meta = MENU_META.get(dish, {})

    is_partial = status == "awaiting_customer" and available > 0 and quantity > available
    available_total = available * unit_price
    if item:
        available_row = (
            f'<div class="sw-bill-row sw-bill-row--available"><span>Available now</span>'
            f'<span>{available} × {money(unit_price)} = {money(available_total)}</span></div>'
            if is_partial
            else ""
        )
        total_label = "Requested total" if is_partial else "Sample total"
        line = f"""
<div class="sw-line-item">
  <div class="sw-line-thumb"><img src="{image_url(meta.get('image', 'table-spread.jpg'))}" alt="" loading="eager"></div>
  <div>
    <div class="sw-line-name">{esc(display_name(dish))}</div>
    <div class="sw-line-note">{quantity} × {money(unit_price)} · {esc(stock_state(item)[0])}</div>
  </div>
  <div class="sw-line-amount">{money(total)}</div>
</div>
"""
        bill = f"""
<div class="sw-bill">
  <div class="sw-bill-row"><span>Quantity</span><span>{quantity}</span></div>
  <div class="sw-bill-row"><span>Unit price</span><span>{money(unit_price)}</span></div>
  {available_row}
  <div class="sw-bill-total"><span>{total_label}</span><strong>{money(total)}</strong></div>
  <div class="sw-bill-note">No tax, service charge, or invented fee is added in this prototype.</div>
</div>
"""
        progress = progress_html(status)
    else:
        draft_ready = bool(st.session_state.get("draft_dish"))
        empty_copy = (
            "Draft ready. Send it to the order desk; the checked order and sample bill will appear here."
            if draft_ready
            else "No order yet. Choose a dish above and build a draft; the checked order and sample bill will appear here."
        )
        line = f"""
<div class="sw-ticket-empty">
  <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">
    <path d="M6.5 3.5h11v17l-2.2-1.5-2.2 1.5-2.2-1.5L8.7 20.5 6.5 19V3.5Z"/><path d="M9.5 8h5M9.5 11.5h5M9.5 15h3"/>
  </svg>
  <p>{esc(empty_copy)}</p>
</div>
"""
        bill = ""
        progress = ""

    hint = STATUS_HINTS.get(status, "The assistant is moving through the sample service flow.")
    partial = ""
    if is_partial:
        partial = f"""
<div class="sw-callout sw-callout--warning" style="margin-top:.75rem">
  {icon("clock", 15)}
  <span><strong>Only {available} in sample stock.</strong>
  You asked for {quantity}. Accept {available} for {money(available_total)}, or choose another dish.</span>
</div>
"""
    if not item:
        outcome = ""
    elif status == "complete":
        outcome = f"""
<div class="sw-callout sw-callout--success" style="margin-top:.75rem">
  {icon("check", 15)}
  <span><strong>Served and settled.</strong> {esc(hint)}</span>
</div>
"""
    elif status == "cancelled":
        reason = current.get("final_result", "").replace("NOT COMPLETED:", "").strip()
        reason_text = f" Reason: {reason}." if reason else ""
        outcome = f"""
<div class="sw-callout sw-callout--error" style="margin-top:.75rem">
  {icon("x", 15)}
  <span><strong>Session closed.</strong>{esc(hint)}{esc(reason_text)}</span>
</div>
"""
    else:
        outcome = f'<div class="sw-ticket-hint">{esc(hint)}</div>'

    render_html(
        f"""
<div class="sw-anchor" id="ticket" aria-hidden="true"></div>
<div class="sw-panel-head" style="border-bottom:0;padding-bottom:.2rem">
  <div>
    <div class="sw-panel-kicker">Sample bill</div>
    <h2 class="sw-ticket-heading">Order ticket</h2>
  </div>
  {status_pill(status)}
</div>
<div class="sw-ticket-rail">
  {line}
  {bill}
  {partial}
  {progress}
  {outcome}
</div>
""",
        unsafe_allow_html=True,
    )

    if partial:
        if st.button(
            f"Accept {available} for {money(available_total)}",
            key="accept-partial",
            type="primary",
            use_container_width=True,
            disabled=not api_available,
            help=None if api_available else "Add GROQ_API_KEY to .env to accept the partial order.",
        ):
            _submit_partial_accept()

    _draft_section(current, api_available)
    render_html(
        '<div class="sw-ticket-fine">Sample values only · No payment is processed · '
        "Stock is not persisted</div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Page composition
# ---------------------------------------------------------------------------

def _mobile_bill(current: dict) -> None:
    order = current["order"]
    total = int(order.get("quantity", 0) or 0) * int(order.get("unit_price_inr", 0) or 0)
    label = "Order total" if total else "No order yet"
    if not total and st.session_state.get("draft_dish"):
        item = MENU_BY_NAME.get(st.session_state.draft_dish)
        if item:
            total = int(st.session_state.get("draft_qty", 1)) * item.price_inr
            label = "Draft total"
    amount = money(total) if total else "Choose a dish"
    render_html(
        f"""
<a class="sw-mobile-bill" href="#ticket" aria-label="Jump to the order ticket">
  <span>{esc(label)} · {esc(amount)}</span>
  <span>View ticket {icon("arrow-right", 13)}</span>
</a>
""",
        unsafe_allow_html=True,
    )


def render_ordering() -> None:
    load_dotenv()
    _ensure_state()
    current = st.session_state.workflow_state
    status = current["status"]
    api_available = _api_available()

    apply_theme()
    render_site_header("demo")

    _utility_bar()
    render_html(_hero(), unsafe_allow_html=True)
    if not api_available:
        render_html(_preview_banner(), unsafe_allow_html=True)

    _menu_section(status)

    with st.container(key="workspace"):
        chat_col, ticket_col = st.columns([1.46, .9], gap="medium")
        with chat_col:
            with st.container(key="conversation-panel"):
                _conversation(current, api_available)
        with ticket_col:
            with st.container(key="ticket-panel"):
                _ticket(current, api_available)

    _mobile_bill(current)
    render_html(
        f"""
<div class="sw-product-foot">
  A classroom prototype · One dish per session · Kitchen and serving are simulated ·
  <a class="sw-text-link" href="/">Back to the overview</a>
</div>
""",
        unsafe_allow_html=True,
    )

