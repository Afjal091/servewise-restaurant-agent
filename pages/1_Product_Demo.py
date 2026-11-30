"""ServeWise product detail page and interactive order assistant."""

import os

import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from servewise.agent import build_graph, initial_state
from servewise.menu import MENU
from servewise.ui import apply_theme, brand_bar


load_dotenv()
st.set_page_config(page_title="ServeWise | Try the order assistant", page_icon="🍽️", layout="wide")
apply_theme()
brand_bar("Live product walkthrough")
st.page_link("app.py", label="Back to the main page")
st.markdown('<div class="sw-eyebrow" style="margin-top:1.3rem">Product detail &amp; interactive prototype</div>', unsafe_allow_html=True)
st.markdown('<div class="sw-page-title">One clear order,<br>from request to total.</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sw-page-copy">Place a sample order in your own words. ServeWise uses a language model to understand the request, then application rules check the menu, stock, and total.</div>',
    unsafe_allow_html=True,
)

SCENARIOS = (
    "Normal service",
    "One kitchen retry",
    "One serving retry",
    "Kitchen and serving recovery",
    "Retry-limit failure",
    "Cooking failure",
)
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
STATUS_HINTS = {
    "new": "Tell us what you would like from the sample menu.",
    "awaiting_customer": "Choose an available quantity or try another dish.",
    "complete": "The total below is calculated from the sample menu.",
    "cancelled": "Reset the demo to start another sample order.",
}
MENU_ICONS = {"paneer butter masala": "🍛", "chicken burger": "🍔", "vegetable biryani": "🍚", "masala dosa": "🥞", "white sauce pasta": "🍝"}


def reset_session(scenario: str) -> None:
    st.session_state.scenario = scenario
    st.session_state.workflow_state = initial_state(scenario)
    st.session_state.graph = None


if "scenario" not in st.session_state:
    reset_session(SCENARIOS[0])

with st.sidebar:
    st.markdown('<div class="sw-section-kicker">Walkthrough controls</div>', unsafe_allow_html=True)
    st.markdown("### Pick a scenario")
    chosen = st.selectbox("Service flow", SCENARIOS, index=SCENARIOS.index(st.session_state.scenario), label_visibility="collapsed")
    if chosen != st.session_state.scenario:
        reset_session(chosen)
        st.rerun()
    if st.button("↻  Reset this demo", use_container_width=True):
        reset_session(st.session_state.scenario)
        st.rerun()
    st.divider()
    st.markdown("**What uses AI**")
    st.caption("Extracts the intent, dish, and quantity from the latest message.")
    st.markdown("**What stays deterministic**")
    st.caption("Menu matching, stock checks, retry limits, and bill calculation.")

current = st.session_state.workflow_state
status = current["status"]
status_label = STATUS_LABELS.get(status, status.replace("_", " ").title())

chat_col, detail_col = st.columns([1.3, 0.82], gap="large")
with chat_col:
    with st.container(border=True):
        st.markdown(
            f'<div class="sw-chat-title">Your order conversation <span class="sw-status" style="float:right">{status_label}</span></div><div class="sw-chat-sub">Sample restaurant · One dish per session · No real order will be placed</div>',
            unsafe_allow_html=True,
        )
        if not current["messages"]:
            st.markdown(
                '<div class="sw-confirm" style="margin:.6rem 0 1rem"><strong>Try this:</strong> “Can I have ten masala dosas?”<br>There are two in sample stock, so the assistant will offer the available quantity.</div>',
                unsafe_allow_html=True,
            )
        for message in current["messages"]:
            if getattr(message, "type", "") == "human":
                with st.chat_message("user", avatar="🧑"):
                    st.write(message.content)
            elif getattr(message, "type", "") == "ai":
                with st.chat_message("assistant", avatar="🍽️"):
                    st.write(message.content)
        if not os.getenv("GROQ_API_KEY"):
            st.info("**AI ordering is ready to connect.** Add a Groq API key to `.env` to process an order. The sample menu and product preview are available without a key.")

    if status not in ("complete", "cancelled"):
        prompt = st.chat_input("Write a dish and quantity, e.g. two masala dosas")
        if prompt:
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                st.error("Add `GROQ_API_KEY` to `.env` and restart Streamlit before submitting an order.")
            else:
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
                    st.rerun()
                except Exception as exc:
                    st.error(f"The order could not be processed ({type(exc).__name__}). Check the API key and configured model.")

with detail_col:
    with st.container(border=True):
        st.markdown('<div class="sw-section-kicker">Order summary</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sw-receipt-label">Current status</div><div class="sw-receipt-value">{status_label}</div>', unsafe_allow_html=True)
        if current["order"]["dish_name"]:
            order = current["order"]
            st.markdown(
                f'<div class="sw-menu-card"><div class="sw-menu-emoji">{MENU_ICONS.get(order["dish_name"], "🍽️")}</div><div><div class="sw-menu-name">{order["dish_name"].title()}</div><div class="sw-menu-desc">Quantity: {order["quantity"]}</div></div><div class="sw-menu-cost">₹{order["unit_price_inr"]}<span class="sw-stock">per item</span></div></div>',
                unsafe_allow_html=True,
            )
            total = order["quantity"] * order["unit_price_inr"]
        else:
            total = 0
            st.markdown('<div class="sw-card-copy">Your order will appear here after you tell us what you would like.</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sw-receipt-total"><small>Estimated sample total</small><strong>₹{total}</strong></div>', unsafe_allow_html=True)
        hint = STATUS_HINTS.get(status, "The assistant is moving through the sample service flow.")
        st.markdown(f'<div class="sw-card-copy">{hint}</div>', unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown('<div class="sw-section-kicker">Sample menu</div>', unsafe_allow_html=True)
        for item in MENU:
            stock_text = "Sold out" if item.stock == 0 else f"{item.stock} available"
            stock_class = "sw-stock low" if item.stock <= 2 else "sw-stock"
            st.markdown(
                f'<div class="sw-menu-card"><div class="sw-menu-emoji">{MENU_ICONS[item.name]}</div><div><div class="sw-menu-name">{item.name.title()}</div><div class="sw-menu-desc">{item.description}</div></div><div class="sw-menu-cost">₹{item.price_inr}<span class="{stock_class}">{stock_text}</span></div></div>',
                unsafe_allow_html=True,
            )

st.markdown(
    '<div class="sw-footer">Demo values are fictional. Kitchen and serving steps are simulated; no restaurant, payment, or inventory system is connected.</div>',
    unsafe_allow_html=True,
)
