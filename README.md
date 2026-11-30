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

From the landing page, choose **Explore the product and try a demo order**. On the product page, choose a workflow scenario and submit an order. To show partial availability, order more masala dosas than the two listed in stock and accept the offered quantity. **Kitchen and serving recovery** combines both retries; **Cooking failure** asks for another dish after the kitchen retry limit; **Retry-limit failure** demonstrates safe cancellation after serving recovery limits are used.

Run the deterministic workflow scenarios without a Groq key: `python test_scenarios.py`. These checks use a small fake intent extractor, so they verify graph transitions and retry accounting rather than LLM response quality.

## Project structure

- `app.py` — promotional landing page.
- `pages/1_Product_Demo.py` — interactive product walkthrough and ordering prototype.
- `servewise/agent.py` — LangGraph workflow and order rules.
- `servewise/menu.py` — sample menu, prices, stock, and item matching.
- `test_scenarios.py` — offline checks for partial orders, recovery, and retry limits.
- `requirements.txt` — Python dependencies.

## Current implementation status

The normal order path has been exercised with a live Groq request: two masala dosas were recognized, checked against the sample stock, and completed with a sample total of ₹240. Failure and retry scenarios are deterministic simulations and have been checked offline; they do not represent live kitchen or restaurant operations. Course reports, presentations, AI usage notes, and demo materials are maintained separately from this source repository.
