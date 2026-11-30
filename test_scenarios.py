"""Deterministic order-flow checks, adapted from the Week 4 reference scenarios.

Run with ``python test_scenarios.py``. The fake extractor keeps these checks
offline; they verify workflow transitions and retry accounting, not LLM quality.
"""

import re
import unittest

from langchain_core.messages import HumanMessage

from servewise.agent import OrderAction, build_graph, initial_state


class FakeStructuredExtractor:
    """Minimal structured-output stand-in for deterministic workflow checks."""

    def with_structured_output(self, schema):
        self.schema = schema
        return self

    def invoke(self, messages):
        system = str(messages[0].content)
        customer_text = str(messages[-1].content).lower()
        partial_offered = "partial quantity offered in the immediately preceding assistant message? True" in system

        dish_aliases = (
            ("paneer butter masala", "paneer butter masala"),
            ("butter paneer", "paneer butter masala"),
            ("paneer", "paneer butter masala"),
            ("chicken burger", "chicken burger"),
            ("burger", "chicken burger"),
            ("vegetable biryani", "vegetable biryani"),
            ("veg biryani", "vegetable biryani"),
            ("biryani", "vegetable biryani"),
            ("masala dosa", "masala dosa"),
            ("dosa", "masala dosa"),
            ("white sauce pasta", "white sauce pasta"),
            ("pasta", "white sauce pasta"),
        )
        dish_name = next((dish for alias, dish in dish_aliases if alias in customer_text), None)
        if dish_name:
            quantity_words = {
                "one": 1,
                "two": 2,
                "three": 3,
                "four": 4,
                "five": 5,
                "ten": 10,
            }
            numeric = re.search(r"\b\d+\b", customer_text)
            quantity = int(numeric.group()) if numeric else next(
                (number for word, number in quantity_words.items() if re.search(rf"\b{word}\b", customer_text)),
                1,
            )
            return OrderAction(intent="new_order", dish_name=dish_name, quantity=quantity)

        if partial_offered and any(word in customer_text for word in ("yes", "okay", "ok", "fine", "accept")):
            return OrderAction(intent="accept_partial")
        if partial_offered and any(word in customer_text for word in ("no", "decline", "different")):
            return OrderAction(intent="decline_partial")
        return OrderAction(intent="out_of_scope")


def run_scripted_order(messages: list[str], scenario: str = "Normal service"):
    graph = build_graph(FakeStructuredExtractor())
    state = initial_state(scenario)
    for text in messages:
        if state["status"] in ("complete", "cancelled"):
            break
        state = graph.invoke(
            {**state, "messages": [*state["messages"], HumanMessage(content=text)]}
        )
    return state


class RestaurantScenarioTests(unittest.TestCase):
    def test_partial_then_reorder_to_sold_out_uses_order_attempts(self):
        """TC1: unrelated -> partial -> sold out -> close after third attempt."""
        state = run_scripted_order(
            [
                "What is the weather today?",
                "I want 5 burgers",
                "No, give me 2 pasta instead",
            ]
        )
        self.assertEqual(state["order_attempts_left"], 0)
        self.assertEqual(state["final_result"], "NOT COMPLETED: order attempts exhausted")

    def test_cook_and_serving_retry_recover_to_completion(self):
        """TC2: initial cook retry + serve failure/re-cook + successful serve."""
        state = run_scripted_order(["2 masala dosas"], "Kitchen and serving recovery")
        self.assertEqual(state["status"], "complete")
        self.assertEqual(state["final_result"], "COMPLETED: ₹240")
        self.assertEqual(state["cook_retries_left"], 0)
        self.assertEqual(state["serve_retries_left"], 1)

    def test_serving_retry_stops_when_cook_retry_budget_is_exhausted(self):
        """TC3: partial order -> reorder -> service retries -> fail safely."""
        state = run_scripted_order(
            ["5 burgers", "No, give me 1 masala dosa"],
            "Retry-limit failure",
        )
        self.assertEqual(state["status"], "cancelled")
        self.assertEqual(
            state["final_result"],
            "NOT COMPLETED: serving failed and kitchen retries exhausted",
        )
        self.assertEqual(state["cook_retries_left"], 0)

    def test_cooking_failure_invites_customer_to_choose_another_dish(self):
        state = run_scripted_order(
            ["2 masala dosas", "1 vegetable biryani"],
            "Cooking failure",
        )
        assistant_text = " ".join(
            message.content for message in state["messages"] if getattr(message, "type", "") == "ai"
        )
        self.assertIn("Please choose another item", assistant_text)
        self.assertEqual(state["status"], "complete")
        self.assertEqual(state["order"]["dish_name"], "vegetable biryani")
        self.assertEqual(state["final_result"], "COMPLETED: ₹190")

    def test_customer_can_accept_a_partial_quantity(self):
        state = run_scripted_order(["10 masala dosas", "Yes, that works"])
        self.assertEqual(state["status"], "complete")
        self.assertEqual(state["order"]["quantity"], 2)
        self.assertEqual(state["final_result"], "COMPLETED: ₹240")


if __name__ == "__main__":
    unittest.main(verbosity=2)
