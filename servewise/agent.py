"""LangGraph workflow for one ServeWise order session."""

from __future__ import annotations

from typing import Annotated, Literal, Optional, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

from .menu import MENU, match_menu_item


ORDER_RETRIES = 3
COOK_RETRIES = 2
SERVE_RETRIES = 2


class OrderAction(BaseModel):
    """Only the intent fields needed to advance the order workflow."""

    intent: Literal["new_order", "accept_partial", "decline_partial", "out_of_scope"] = Field(
        description="Classify the latest customer message using the instructions and current order state."
    )
    dish_name: Optional[str] = Field(default=None, description="Dish name from the user's request")
    quantity: Optional[int] = Field(default=None, ge=1, description="Requested quantity; use 1 if omitted")


class Order(TypedDict):
    dish_name: str
    quantity: int
    available_quantity: int
    unit_price_inr: int


class OrderState(TypedDict):
    messages: Annotated[list, add_messages]
    order: Order
    status: str
    order_attempts_left: int
    cook_retries_left: int
    serve_retries_left: int
    demo_cook_failures_left: int
    demo_serve_failures_left: int
    final_result: str


def initial_state(scenario: str = "Normal service") -> OrderState:
    """Create a clean session with a repeatable demo failure plan."""
    failure_plan = {
        "Normal service": (0, 0),
        "One kitchen retry": (1, 0),
        "One serving retry": (0, 1),
        "Kitchen and serving recovery": (1, 1),
        "Retry-limit failure": (1, 2),
        "Cooking failure": (3, 0),
    }
    cook_failures, serve_failures = failure_plan.get(scenario, (0, 0))
    return {
        "messages": [],
        "order": {"dish_name": "", "quantity": 0, "available_quantity": 0, "unit_price_inr": 0},
        "status": "new",
        "order_attempts_left": ORDER_RETRIES,
        "cook_retries_left": COOK_RETRIES,
        "serve_retries_left": SERVE_RETRIES,
        "demo_cook_failures_left": cook_failures,
        "demo_serve_failures_left": serve_failures,
        "final_result": "",
    }


def _latest_customer_message(state: OrderState) -> HumanMessage:
    for message in reversed(state["messages"]):
        if isinstance(message, HumanMessage):
            return message
    raise ValueError("The order graph needs a customer message.")


def _menu_text() -> str:
    return "\n".join(
        f"- {item.name}: ₹{item.price_inr}, stock {item.stock}"
        for item in MENU
    )


def _parse_order(llm, state: OrderState) -> OrderAction:
    partial_offer = state["status"] == "awaiting_customer" and state["order"]["available_quantity"] > 0
    instructions = f"""You classify one message for a restaurant ordering assistant.
Allowed intents:
- new_order: the user requests a menu item and quantity (quantity defaults to 1).
- accept_partial: the user agrees to take the available smaller quantity that was just offered.
- decline_partial: the user declines the offered smaller quantity without giving a new complete order.
- out_of_scope: anything else, including unrelated questions.

Use only the latest user message. Never invent a dish. Return the dish wording the user used.
Menu:
{_menu_text()}
Was a partial quantity offered in the immediately preceding assistant message? {partial_offer}
"""
    parser = llm.with_structured_output(OrderAction)
    return parser.invoke([SystemMessage(content=instructions), _latest_customer_message(state)])


def _say(state: OrderState, text: str, **updates) -> dict:
    return {
        "messages": [AIMessage(content=text)],
        "status": updates.pop("status", state["status"]),
        **updates,
    }


def _intake(llm):
    def node(state: OrderState) -> dict:
        try:
            action = _parse_order(llm, state)
        except Exception as exc:  # Keep provider/structured-output failures visible to the user.
            return _say(
                state,
                f"I couldn't read that order just now ({type(exc).__name__}). Please try again with a dish and quantity.",
                status="awaiting_customer",
            )

        if action.intent == "new_order" and action.dish_name:
            order = {
                "dish_name": action.dish_name.strip().lower(),
                "quantity": max(1, action.quantity or 1),
                "available_quantity": 0,
                "unit_price_inr": 0,
            }
            return {"order": order, "status": "checking_order"}

        partial_offer = state["status"] == "awaiting_customer" and state["order"]["available_quantity"] > 0
        if action.intent == "accept_partial" and partial_offer:
            order = dict(state["order"])
            order["quantity"] = order["available_quantity"]
            return _say(
                state,
                f"Okay, I’ll send {order['quantity']} × {order['dish_name']} to the kitchen.",
                order=order,
                status="confirmed",
            )

        if action.intent == "decline_partial" and partial_offer:
            order = {"dish_name": "", "quantity": 0, "available_quantity": 0, "unit_price_inr": 0}
            return _say(
                state,
                "No problem. What else would you like from the menu?",
                order=order,
                status="awaiting_customer",
            )

        attempts = state["order_attempts_left"] - 1
        if attempts <= 0:
            return _say(
                state,
                "I can only help with restaurant orders. I’m closing this session after three unsuccessful order attempts.",
                order_attempts_left=0,
                status="cancelled",
                final_result="NOT COMPLETED: order attempts exhausted",
            )
        return _say(
            state,
            "I’m the restaurant order assistant. Please tell me a menu item and quantity, such as ‘two masala dosas.’",
            order_attempts_left=attempts,
            status="awaiting_customer",
        )

    return node


def _check_order(state: OrderState) -> dict:
    order = dict(state["order"])
    item = match_menu_item(order["dish_name"])
    if item is None or item.stock == 0:
        attempts = state["order_attempts_left"] - 1
        if attempts <= 0:
            return _say(
                state,
                "Sorry, I couldn’t complete the order after three attempts. This session is closed.",
                order_attempts_left=0,
                status="cancelled",
                final_result="NOT COMPLETED: order attempts exhausted",
            )
        label = order["dish_name"] if item is None else item.name
        return _say(
            state,
            f"{label.title()} isn’t available right now. Try one of the items listed in the menu.",
            order_attempts_left=attempts,
            status="awaiting_customer",
        )

    order["dish_name"] = item.name
    order["available_quantity"] = item.stock
    order["unit_price_inr"] = item.price_inr
    if order["quantity"] > item.stock:
        attempts = state["order_attempts_left"] - 1
        if attempts <= 0:
            return _say(
                state,
                "Sorry, I couldn’t complete the order after three attempts. This session is closed.",
                order=order,
                order_attempts_left=0,
                status="cancelled",
                final_result="NOT COMPLETED: order attempts exhausted",
            )
        return _say(
            state,
            f"I can prepare {item.stock} × {item.name} right now, but you requested {order['quantity']}. Say yes to accept {item.stock}, or place a different order.",
            order=order,
            order_attempts_left=attempts,
            status="awaiting_customer",
        )

    return _say(
        state,
        f"Confirmed: {order['quantity']} × {item.name} at ₹{item.price_inr} each. I’m sending it to the kitchen.",
        order=order,
        status="confirmed",
    )


def _cook(state: OrderState) -> dict:
    if state["demo_cook_failures_left"] > 0:
        remaining_failures = state["demo_cook_failures_left"] - 1
        if state["cook_retries_left"] > 0:
            return _say(
                state,
                "The kitchen hit a simulated problem. I’m retrying the dish now.",
                demo_cook_failures_left=remaining_failures,
                cook_retries_left=state["cook_retries_left"] - 1,
                status="cook_retry",
            )
        return _say(
            state,
            "I’m sorry; the kitchen couldn’t prepare that dish after its retries. Please choose another item from the menu.",
            order={"dish_name": "", "quantity": 0, "available_quantity": 0, "unit_price_inr": 0},
            demo_cook_failures_left=remaining_failures,
            status="awaiting_customer",
            final_result="",
        )

    return _say(state, "Your order is ready. I’m sending it for serving.", status="ready")


def _serve(state: OrderState) -> dict:
    if state["demo_serve_failures_left"] > 0:
        remaining_failures = state["demo_serve_failures_left"] - 1
        if state["serve_retries_left"] > 0 and state["cook_retries_left"] > 0:
            return _say(
                state,
                "Serving went wrong in this demo. I’m remaking the dish and will serve it again.",
                demo_serve_failures_left=remaining_failures,
                serve_retries_left=state["serve_retries_left"] - 1,
                cook_retries_left=state["cook_retries_left"] - 1,
                status="serve_retry",
            )
        reason = (
            "serving retries exhausted"
            if state["serve_retries_left"] <= 0
            else "serving failed and kitchen retries exhausted"
        )
        return _say(
            state,
            "I’m sorry; I can’t complete serving this order within the retry limit. The order is cancelled.",
            demo_serve_failures_left=remaining_failures,
            status="cancelled",
            final_result=f"NOT COMPLETED: {reason}",
        )

    order = state["order"]
    total = order["quantity"] * order["unit_price_inr"]
    return _say(
        state,
        f"Order complete. {order['quantity']} × {order['dish_name']} — total ₹{total}. Enjoy your meal!",
        status="complete",
        final_result=f"COMPLETED: ₹{total}",
    )


def build_graph(llm):
    """Build a workflow whose state transitions and retry limits stay in Python."""
    graph = StateGraph(OrderState)
    graph.add_node("intake", _intake(llm))
    graph.add_node("check_order", _check_order)
    graph.add_node("cook", _cook)
    graph.add_node("serve", _serve)

    graph.add_edge(START, "intake")
    graph.add_conditional_edges(
        "intake",
        lambda state: "check_order" if state["status"] == "checking_order" else (
            "cook" if state["status"] == "confirmed" else END
        ),
        {"check_order": "check_order", "cook": "cook", END: END},
    )
    graph.add_conditional_edges(
        "check_order",
        lambda state: "cook" if state["status"] == "confirmed" else END,
        {"cook": "cook", END: END},
    )
    graph.add_conditional_edges(
        "cook",
        lambda state: "cook" if state["status"] == "cook_retry" else (
            "serve" if state["status"] == "ready" else END
        ),
        {"cook": "cook", "serve": "serve", END: END},
    )
    graph.add_conditional_edges(
        "serve",
        lambda state: "cook" if state["status"] == "serve_retry" else END,
        {"cook": "cook", END: END},
    )
    return graph.compile()
