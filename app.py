"""ServeWise promotional landing page for small restaurant teams."""

import streamlit as st

from servewise.menu import MENU
from servewise.ui import apply_theme, brand_bar


st.set_page_config(page_title="ServeWise | Orders, made clearer", page_icon="🍽️", layout="wide")
apply_theme()
brand_bar()

hero_copy, hero_art = st.columns([1.05, 0.95], gap="large", vertical_alignment="center")
with hero_copy:
    st.markdown('<div class="sw-eyebrow">A calmer way to take the next order</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sw-page-title" style="font-size:clamp(2.9rem,5.4vw,4.6rem);max-width:650px">Good service starts with getting the order <span style="color:#276b4b">right.</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="sw-copy">Meet the conversational order assistant built for busy counters. Guests order naturally; ServeWise confirms what is available and shows a clear total.</div>',
        unsafe_allow_html=True,
    )
    st.page_link("pages/1_Product_Demo.py", label="Explore the product")
    st.caption("A classroom prototype · Sample menu · No real orders or payments")

with hero_art:
    st.markdown(
        """
        <div class="sw-hero-visual">
          <div class="sw-orbit"></div><div class="sw-orbit orbit-two"></div>
          <div class="sw-float top">✦ &nbsp;Clear order, every time</div>
          <div class="sw-order-card">
            <div class="sw-order-head"><span>Today's order</span><span class="sw-live">Ready to confirm</span></div>
            <div class="sw-dish-row"><div class="sw-food-icon">🥞</div><div><div class="sw-dish-title">Masala dosa</div><div class="sw-dish-sub">Crisp, golden &amp; freshly made</div></div><div class="sw-price">× 2</div></div>
            <div class="sw-confirm">“Can I get two masala dosas?”<br><strong>In stock · ₹120 each</strong></div>
            <div class="sw-total"><span>Estimated total</span><span>₹240</span></div>
          </div>
          <div class="sw-float bottom">✓ &nbsp;Stock checked before confirm</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="sw-section-head"><div><div class="sw-section-kicker">Why ServeWise</div><div class="sw-section-title">The little details that keep service moving.</div></div><div class="sw-section-note">Simple by design. Clear at every step.</div></div>',
    unsafe_allow_html=True,
)
features = [
    ("💬", "Understand the request", "The language model turns an everyday sentence into a dish, quantity, and order intent."),
    ("📋", "Check what is available", "Application rules match the menu and explain when only a smaller quantity is in stock."),
    ("₹", "Show a reliable total", "Python applies the listed sample price and calculates the total after the order completes."),
]
feature_cols = st.columns(3, gap="medium")
for col, (icon, title, copy) in zip(feature_cols, features):
    with col:
        st.markdown(
            f'<div class="sw-feature-card"><div class="sw-feature-icon">{icon}</div><div class="sw-card-title">{title}</div><div class="sw-card-copy">{copy}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown(
    '<div class="sw-section-head"><div><div class="sw-section-kicker">A peek at the menu</div><div class="sw-section-title">Built around familiar favourites.</div></div><div class="sw-section-note">Example dishes and prices for the demo</div></div>',
    unsafe_allow_html=True,
)
menu_cols = st.columns(3, gap="medium")
menu_icons = {"paneer butter masala": "🍛", "chicken burger": "🍔", "vegetable biryani": "🍚", "masala dosa": "🥞", "white sauce pasta": "🍝"}
for col, item in zip(menu_cols, MENU[:3]):
    with col:
        st.markdown(
            f'<div class="sw-menu-card"><div class="sw-menu-emoji">{menu_icons[item.name]}</div><div><div class="sw-menu-name">{item.name.title()}</div><div class="sw-menu-desc">{item.description}</div></div><div class="sw-menu-cost">₹{item.price_inr}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown(
    '<div class="sw-section-head" id="how-it-works"><div><div class="sw-section-kicker">Behind the counter</div><div class="sw-section-title">A human request. A predictable flow.</div></div></div>',
    unsafe_allow_html=True,
)
steps = [
    ("01", "Customer asks", "A guest types a dish and quantity in their own words."),
    ("02", "AI understands", "A hosted language model extracts the order details."),
    ("03", "Rules take over", "Python checks the menu, stock, retry limits, and price."),
    ("04", "Total is confirmed", "The assistant shows the next step and calculated receipt."),
]
step_cols = st.columns(4, gap="small")
for col, (number, title, copy) in zip(step_cols, steps):
    with col:
        st.markdown(
            f'<div class="sw-step-card"><div class="sw-step-number">STEP {number}</div><div class="sw-card-title">{title}</div><div class="sw-card-copy">{copy}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown(
    '<div class="sw-section-head"><div><div class="sw-section-kicker">Made for small teams</div><div class="sw-section-title">Designed for the person keeping the counter moving.</div></div></div>',
    unsafe_allow_html=True,
)
persona_col, boundary_col = st.columns([1.1, 1], gap="medium")
with persona_col:
    st.markdown(
        '<div class="sw-persona-card"><div class="sw-section-kicker">Illustrative customer</div><div class="sw-card-title" style="font-size:1.35rem">Aarav, independent café owner</div><div class="sw-card-copy" style="font-size:.96rem">A small team, a busy takeaway counter, and lots of quick corrections. Aarav wants the order and availability to be clear without slowing the line.</div></div>',
        unsafe_allow_html=True,
    )
with boundary_col:
    st.markdown(
        '<div class="sw-persona-card"><div class="sw-section-kicker">Prototype boundaries</div><div class="sw-card-title" style="font-size:1.35rem">Helpful demo, honest limits.</div><div class="sw-card-copy" style="font-size:.96rem">One dish per session. Sample stock and prices. Simulated kitchen steps. No restaurant connection, persistent inventory, payment, or POS integration.</div></div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="sw-footer">ServeWise · Conversational order clarity for small restaurants <span style="float:right">A GenAI classroom prototype</span></div>', unsafe_allow_html=True)
