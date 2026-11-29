# ServeWise

ServeWise is a GenAI product concept for small restaurant counters. Its promotional landing page introduces the use case and target customer; the product detail page explains the concept and links to a working order-assistant prototype.

The language model interprets a customer's words and produces a typed order intent. Python validates stock, prices, retry limits, and totals. LangGraph moves the order through those deterministic steps and their recovery paths. The marketing pages make those product boundaries visible to a judge or prospective user.

## Scope

- One dish per order session, using a small in-memory demo menu.
- Natural-language dish and quantity extraction through Groq.
- Partial and sold-out order handling.
- Simulated kitchen and serving retry flows.
- A predictable bill calculated by Python.
- Promotional landing page with product concept and illustrative customer persona.
- Product detail page with sample menu, working demo CTA, chat, and scenario controls.

There are no real restaurant integrations, payments, reservations, or shared inventory. The menu is sample data and stock is not persisted between sessions.

## Run locally

1. Create a Groq API key and put it in `.env` as `GROQ_API_KEY=...`.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Start the two-page site: `streamlit run app.py`.

Set `GROQ_MODEL` to override the default model. The API is used for intent extraction; customer prompts, menu, stock, retries, workflow, and billing are handled or validated by application logic.

## Demo path

From the landing page, choose **Explore the product and try a demo order**. On the product page, choose a workflow scenario and submit an order. To show partial availability, order more masala dosas than the two listed in stock and accept the offered quantity. The other scenarios seed controlled kitchen or serving failures.

## Project materials

- `PROJECT_BRIEF.md` — problem, users, scope, and success criteria.
- `AI_USAGE_LOG.md` — AI tools used while building and what they contributed.
- `DEMO_SCRIPT.md` — repeatable video walkthrough.
- `app.py` — Main promotional page.
- `pages/1_Product_Demo.py` — Product detail page and live prototype.
- `servewise/agent.py` — LangGraph workflow and menu rules.

## Current implementation status

The Streamlit landing and product pages have been launched locally and the page content has been reviewed. The live AI order flow has not been evaluated because it needs a Groq API key. Add team details and actual order-flow evidence to the report and slides before submission. The supplied capstone report is a course form, and the supplied PowerPoint is a brief workbook containing examples and blank work pages; neither is a finished project deck.
