"""ServeWise product detail page and working order-assistant prototype."""

import os

import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from servewise.agent import build_graph, initial_state
from servewise.menu import MENU


load_dotenv()
SCENARIOS = ("Normal service", "One kitchen retry", "One serving retry")


def reset_session(scenario: str) -> None:
    st.session_state.scenario = scenario
    st.session_state.workflow_state = initial_state(scenario)
    st.session_state.graph = None


if "scenario" not in st.session_state:
    reset_session(SCENARIOS[0])

st.title("ServeWise product detail")
st.caption("A natural-language ordering concept for independent restaurants")
st.markdown("## One clear order, from request to total")
st.write("ServeWise interprets a customer's words, checks the sample menu and stock, then explains the next step. The model extracts intent; deterministic code owns availability, retry limits, and arithmetic.")

overview, control = st.columns([1.7, 1])
with overview:
    st.markdown("### What the concept includes")
    st.markdown("- Natural-language dish and quantity extraction\n- Menu matching with sold-out and partial-stock handling\n- A LangGraph order flow with bounded kitchen and serving retries\n- A final total calculated from the sample menu")
    st.markdown("### Who it is for")
    st.write("Independent cafés and small takeaway counters that need a simple way to confirm common single-item orders. The current build is a classroom prototype, not an operational point-of-sale product.")
with control:
    st.markdown("### Sample menu")
    for item in MENU:
        available = f"{item.stock} in sample stock" if item.stock else "Sold out in sample stock"
        st.markdown(f"**{item.name.title()}** · ₹{item.price_inr}  \n{available}")

st.divider()
st.header("Try the assistant")
st.write("Place a sample order in your own words. Try ordering more than the available stock to see the partial-quantity choice.")

with st.sidebar:
    st.header("Demo controls")
    chosen = st.selectbox("Workflow scenario", SCENARIOS, index=SCENARIOS.index(st.session_state.scenario))
    if chosen != st.session_state.scenario:
        reset_session(chosen)
        st.rerun()
    if st.button("Reset demo", use_container_width=True):
        reset_session(st.session_state.scenario)
        st.rerun()
    st.divider()
    st.markdown("**AI step**")
    st.write("Extracts the latest message into an order intent, dish, and quantity.")
    st.markdown("**Application steps**")
    st.write("Validate menu and stock, route retries, compute the total.")

chat_col, receipt_col = st.columns([1.7, 1], gap="large")
with chat_col:
    if not os.getenv("GROQ_API_KEY"):
        st.info("The interactive order demo needs a Groq API key. Add `GROQ_API_KEY` to `.env` in the project folder and restart Streamlit.")
    if not st.session_state.workflow_state["messages"]:
        st.caption("Suggested first message: “Can I have two masala dosas?”")

    for message in st.session_state.workflow_state["messages"]:
        if getattr(message, "type", "") == "human":
            with st.chat_message("user"):
                st.write(message.content)
        elif getattr(message, "type", "") == "ai":
            with st.chat_message("assistant"):
                st.write(message.content)

    state = st.session_state.workflow_state
    if state["status"] not in ("complete", "cancelled"):
        prompt = st.chat_input("What would you like to order?")
        if prompt:
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                st.error("Add a Groq API key to `.env` and restart the app to process an order.")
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
                    st.error(f"The order could not be processed ({type(exc).__name__}). Check the configured API model and key.")

with receipt_col:
    st.markdown("### Order status")
    final_state = st.session_state.workflow_state
    st.write(final_state["status"].replace("_", " ").title())
    if final_state["order"]["dish_name"]:
        order = final_state["order"]
        st.write(f"**Dish:** {order['dish_name'].title()}")
        if order["quantity"]:
            st.write(f"**Quantity:** {order['quantity']}")
        if order["unit_price_inr"] and order["quantity"]:
            st.write(f"**Estimated total:** ₹{order['unit_price_inr'] * order['quantity']}")
    if final_state["status"] in ("complete", "cancelled"):
        st.success(final_state["final_result"])

st.caption("All menu, stock, retry, and billing values are sample data. No order is placed with a restaurant.")
