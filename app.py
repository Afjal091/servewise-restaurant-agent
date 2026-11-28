"""ServeWise promotional landing page for the product marketing project."""

import streamlit as st

st.set_page_config(page_title="ServeWise | Clearer restaurant ordering", page_icon="🍽️", layout="wide")
st.markdown(
    """
    <style>
    .hero { padding: 3.4rem 3rem; border-radius: 1.2rem; background: linear-gradient(125deg,#13251f,#28614e); color: #fff; }
    .hero h1 { color: #fff; font-size: 3rem; margin: .35rem 0 1rem; }
    .hero p { color: #e0eee7; font-size: 1.15rem; max-width: 48rem; }
    .eyebrow { color: #acd7bd; text-transform: uppercase; letter-spacing: .14em; font-size: .8rem; }
    </style>
    <div class="hero">
      <div class="eyebrow">A clearer way to take the next order</div>
      <h1>Good service starts with getting the order right.</h1>
      <p>ServeWise is a conversational ordering assistant concept for small restaurants. Customers can order in their own words; the assistant checks a sample menu, explains stock limits, and calculates the total.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.write("")
st.page_link("pages/1_Product_Demo.py", label="Explore the product and try a demo order", icon="🍽️", use_container_width=True)

st.markdown("### Designed for a familiar service problem")
st.write("Busy counters handle shorthand, quantities, sold-out items, and corrections in quick succession. ServeWise demonstrates how a language model can interpret a request while application rules keep stock and pricing predictable.")

col_a, col_b, col_c = st.columns(3)
with col_a:
    st.markdown("#### Speak naturally")
    st.write("Ask for a dish and quantity in an everyday sentence.")
with col_b:
    st.markdown("#### Know what is available")
    st.write("The assistant checks a sample menu and offers a smaller quantity when stock is limited.")
with col_c:
    st.markdown("#### See the total")
    st.write("The application calculates the bill from its menu prices after the order completes.")

st.markdown("### How ServeWise handles an order")
st.markdown("**Customer request → AI extracts intent → Python validates menu and stock → LangGraph manages kitchen and serving steps → Python calculates the bill**")
st.caption("The AI interprets language. It does not set prices, change stock, or approve a transaction.")

st.markdown("### Intended customer")
persona, detail = st.columns([1, 2])
with persona:
    st.markdown("**Aarav, 29**  \nIndependent café owner")
with detail:
    st.write("Aarav handles takeaway orders with a small team. He wants fewer misunderstandings at the counter and a clear way to explain when an item is unavailable. This persona is illustrative, and the prototype is not connected to a live restaurant.")

st.markdown("### Product limits")
st.write("The prototype accepts one dish per session and uses sample prices and stock. Cooking and serving are simulated. It does not send orders to a kitchen, persist inventory, take payment, or connect to a point-of-sale system.")
