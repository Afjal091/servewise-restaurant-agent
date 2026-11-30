# ServeWise project brief

## Problem

Small restaurants take orders through short, informal conversations. A customer may ask for a quantity the kitchen cannot supply, or a preparation/serving step may fail. A simple chat interface should understand the request, check the available menu, and explain the next step clearly.

## Proposed solution

ServeWise is a product concept for conversational restaurant ordering. Its promotional page presents the problem, value, features, and target customer. Its product detail page explains the order flow and links to an assistant prototype. A language model converts a customer's message into a structured intent; a LangGraph workflow validates the order against a demo menu, routes it through simulated kitchen and serving steps, and handles retries. Ordinary Python code performs stock checks, retry accounting, and bill calculation.

## Intended users

Independent café owners considering a clearer way to handle takeaway orders; customers placing a simple one-dish order; and students demonstrating how a GenAI agent can coordinate workflow steps and recover from failures.

## Illustrative customer persona

**Aarav, 29, independent café owner.** Aarav handles takeaway orders with a small team. He wants fewer misunderstandings at the counter and a clear way to explain when an item is unavailable. This persona is illustrative and has not been validated through customer research.

## Product marketing deliverables

1. Main promotional page introducing ServeWise and its customer problem.
2. Product detail page describing features and linking to the order-assistant demonstration.
3. Clear CTA navigation from the promotional page to the product experience.
4. Project report, presentation, and video walkthrough based on the supplied SIC materials.

## Minimum complete scope

1. Accept a food order written in natural language.
2. Extract one dish and a positive quantity.
3. Check that the item exists and compare the quantity with sample stock.
4. Ask the customer to accept a partial quantity or choose another item when stock is short.
5. Simulate cooking and serving; explain and retry seeded failures within fixed limits.
6. Calculate and display a receipt after a successful serving flow.

## Success criteria for the demo

- The assistant extracts a dish and quantity from a normal sentence.
- An unavailable or partially available dish leads to a clear customer choice.
- A selected demo scenario produces the intended kitchen/serving recovery path.
- A completed order shows a deterministic subtotal.
- Out-of-scope messages do not trigger a food order.

These criteria are targets. The landing and product pages have been launched locally, and five offline workflow checks pass using a fake extractor. Live order-flow results are not claimed until the scenarios are run with the hosted model.

## Deliberate limits

The app uses an in-memory sample menu, handles one dish per session, and simulates cooking/serving. It does not place a real order, reserve inventory across users, accept payment, or connect to a restaurant POS.
