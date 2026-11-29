"""Fill the SIC capstone report template with the current ServeWise draft."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


ROOT = Path(__file__).resolve().parent
TEMPLATE = Path("/Users/harshitmittal/Downloads/SIC_AI_Capstone Project_Final Report.docx")
OUTPUT = ROOT / "ServeWise_Capstone_Project_Report.docx"
DOCUMENT_PART = "word/document.xml"
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
W = "{%s}" % NS["w"]

SECTION_CONTENT = {
    "1.1. Background Information": [
        "Small takeaway counters handle short, informal orders while staff also answer questions and check what is available. Misheard dish names or quantities can lead to corrections and unclear expectations. ServeWise explores a focused product idea: a conversational assistant that interprets one menu order, checks sample stock, and communicates the next step.",
        "The target customer is an independent café owner with a small team and a simple menu. The concept is intentionally limited to one dish per session so the prototype can show the complete path from natural-language request to a calculated total.",
    ],
    "1.2. Motivation and Objective": [
        "The objective is to present and demonstrate a practical GenAI product concept, not to claim a production restaurant system. The customer-facing website contains a main promotional page and a product detail page. A CTA links the visitor to a working ordering prototype.",
        "The prototype should extract a dish and quantity from a customer's sentence, validate the order against a small menu, offer an available quantity when stock is short, explain simulated service retries, and calculate the final bill with application code. No performance results are claimed until the demo has been run and recorded.",
    ],
    "1.3. Members and Role Assignments": [
        "Team name: [Complete before submission]. Add each actual team member and their contribution in the cover fields and team review table. Do not assign work to a person who did not complete it.",
    ],
    "1.4. Schedule and Milestones": [
        "Milestones for this draft: (1) choose the restaurant-agent concept and inspect the Week 4 reference implementation; (2) build the menu and LangGraph workflow; (3) create the promotional and product detail pages; (4) prepare this report and presentation; (5) run and record the required demo, then update the results with observed evidence. Add actual dates and team responsibilities before submission.",
    ],
    "2.1. Data Acquisition": [
        "No external dataset is used. Menu names, descriptions, prices, and stock are small, manually defined demonstration values in servewise/menu.py. The values are synthetic and do not describe a real restaurant. Customer messages are supplied interactively during the demo and sent to the configured model for intent extraction.",
    ],
    "2.2. Training Methodology": [
        "No model was trained or fine-tuned. At runtime, the application calls a hosted Groq model (default ID: openai/gpt-oss-120b) through LangChain and requests a Pydantic structured output containing intent, dish name, and quantity. The model is used for language interpretation; ordinary Python code validates menu availability, stock, retry limits, and prices.",
        "Development assistance: ChatGPT/Codex was used in this session to scope and implement code, interface wording, and draft materials. The team should review and understand the code, record any further tools and prompts actually used, and update this disclosure before submitting.",
    ],
    "2.3. Workflow": [
        "A customer enters a message. The model classifies it as a new order, acceptance or rejection of an offered partial quantity, or an out-of-scope message. The menu matcher resolves common dish variants. If stock is insufficient, the assistant asks whether the customer accepts the available quantity. Confirmed orders pass through bounded, deterministic cook and serve nodes in LangGraph. Python calculates the total only after successful serving. Seeded failure scenarios make retry paths repeatable for a presentation.",
    ],
    "2.4. System Design": [
        "Browser (Streamlit promotional page) → product detail page → customer message → ChatGroq structured intent extraction → LangGraph state workflow → Python menu/stock validation → simulated cook/serve steps → Python total → receipt in the chat.",
        "The repository separates the interface (app.py and pages/1_Product_Demo.py), workflow (servewise/agent.py), sample menu and matching (servewise/menu.py), environment configuration, and submission materials. The app currently uses in-memory session state and has no database or restaurant integration.",
    ],
    "3.1. Data Preprocessing": [
        "There is no training dataset to preprocess. The latest customer message is passed to the hosted model with instructions and the sample menu. The returned structured intent is validated by Pydantic; a Python menu matcher then maps the dish text to a configured item. Input sanitation and broader multilingual handling are future work.",
    ],
    "3.2. Exploratory Data Analysis (EDA)": [
        "EDA is not applicable to this prototype because it uses no collected dataset. The menu is configuration data for the demo, not a sample from which statistical conclusions can be drawn. No customer research or demand analysis has been completed.",
    ],
    "3.3. Modeling": [
        "The only language model component is hosted inference for structured intent extraction. There is no custom model, fine-tuning, retrieval-augmented generation, or claim of model accuracy. The deterministic application workflow limits what the model can affect: it cannot set prices, change stock, initiate payment, or place a real order.",
    ],
    "3.4. User Interface": [
        "The main promotional page uses a branded green-and-cream visual system, a product-order illustration, menu previews, benefit cards, a customer persona, and a direct CTA to the product detail page. The product page presents the chat in a bordered conversation panel beside a sample menu and order-summary card, with selectable normal, individual retry, combined recovery, and retry-limit scenarios. If no API key is configured, the page explains how to connect the hosted model.",
    ],
    "3.5. Testing and Improvements": [
        "Implementation status: the landing and product pages were launched locally and their content rendered. Four deterministic workflow checks passed with a fake intent extractor: order-attempt exhaustion, combined kitchen and serving recovery, retry-limit cancellation, and acceptance of a partial quantity. These checks validate graph transitions and retry counters, not model quality. No live Groq order was processed because no API key was configured, and no customer evaluation has been completed. Before submission, verify main-to-detail navigation and run the same scenarios with the hosted model. Record the model ID, environment, observed outputs, and fixes. Do not report expected behavior as a measured result.",
        "GenAI disclosure: ChatGPT/Codex assisted with project scoping, code, UI copy, and report/presentation drafting. The runtime assistant uses Groq-hosted openai/gpt-oss-120b by default to extract structured order intent. Record exact prompts, tools, dates, selected outputs, and human changes in AI_USAGE_LOG.md. The persona is illustrative rather than research-based.",
    ],
    "4.1. Accomplishments and Benefits": [
        "The current draft defines a product concept, intended user, two marketing pages, a working assistant flow, and explicit system boundaries. It demonstrates a bounded GenAI use case in which language interpretation is combined with deterministic application logic. Potential benefits such as fewer order misunderstandings are design goals, not measured outcomes.",
    ],
    "4.2. Future Improvements": [
        "Next: configure the API key; record real demo and video evidence; replace placeholders; gather café feedback; support multi-item and dietary requests; improve language and ambiguity handling; and evaluate documented scenarios. Persistent stock, kitchen, payment, and POS links are future work.",
    ],
}


def all_text(element) -> str:
    return "".join(element.xpath(".//w:t/text()", namespaces=NS)).strip()


def sdt_tag(sdt) -> str:
    node = sdt.find("w:sdtPr/w:tag", NS)
    return node.get(W + "val", "") if node is not None else ""


def make_run(text: str, paragraph):
    run = etree.Element(W + "r")
    paragraph_rpr = paragraph.find("w:pPr/w:rPr", NS)
    if paragraph_rpr is not None:
        rpr = deepcopy(paragraph_rpr)
        for highlight in rpr.findall("w:highlight", NS):
            rpr.remove(highlight)
        run.append(rpr)
    text_node = etree.SubElement(run, W + "t")
    if text[:1].isspace() or text[-1:].isspace():
        text_node.set("{%s}space" % "http://www.w3.org/XML/1998/namespace", "preserve")
    text_node.text = text
    return run


def fill_slot(slot, paragraphs: list[str]) -> None:
    if etree.QName(slot).localname == "p":
        available = [slot]
    else:
        content = slot.find("w:sdtContent", NS)
        leaf_controls = content.xpath(".//w:sdt[not(.//w:sdt)]", namespaces=NS)
        target = leaf_controls[-1] if leaf_controls else slot
        target_content = target.find("w:sdtContent", NS)
        available = target_content.findall("w:p", NS) if target_content is not None else []
        available = [p for p in available if not p.xpath(".//w:br[@w:type='page']", namespaces=NS)]
    if not available:
        raise ValueError(f"No paragraph slot in content control {sdt_tag(slot)}")
    chunks = list(paragraphs)
    if len(chunks) > len(available):
        # Preserve the existing slot structure and use one paragraph for overflow.
        chunks = chunks[: len(available) - 1] + [" ".join(chunks[len(available) - 1 :])]
    for paragraph, text in zip(available, chunks):
        paragraph.append(make_run(text, paragraph))
    for paragraph in available[len(chunks) :]:
        paragraph.getparent().remove(paragraph)


def main() -> None:
    with ZipFile(TEMPLATE) as source:
        parts = {name: source.read(name) for name in source.namelist()}
    root = etree.fromstring(parts[DOCUMENT_PART])
    body = root.find(".//w:body", NS)

    # Fill cover content controls by their displayed placeholder text.
    replacements = {
        "< Project Title >": "ServeWise Restaurant Ordering Assistant",
        "< Date (DD/MM/YY) >": "28/11/26",
        "Team Name": "[Team Name]",
        "2.4. System Diagram": "2.4. System Design",
        "<Member 1>": "[Member 1 name]",
        "<Member 2>": "[Member 2 name]",
        "<Member 3>": "[Member 3 name]",
        "<Member 4>": "[Member 4 name]",
        "<Member 5>": "[Member 5 name]",
        "<ATTACH A TEAM PICTURE HERE>": "Add team photograph before submission",
    }
    for sdt in root.xpath("//w:sdt", namespaces=NS):
        current = all_text(sdt)
        replacement_key = current if current in replacements else current.strip()
        if replacement_key in replacements:
            text_nodes = sdt.xpath(".//w:t", namespaces=NS)
            if text_nodes:
                text_nodes[0].text = replacements[replacement_key]
                for extra in text_nodes[1:]:
                    extra.text = ""

    # Remove the workbook's highlighted empty TOC placeholder and keep body headings with their text.
    for control in root.xpath("//w:sdt[w:sdtPr/w:tag[@w:val='goog_rdk_51']]", namespaces=NS):
        for highlight in control.xpath(".//w:highlight", namespaces=NS):
            highlight.getparent().remove(highlight)
        for text_node in control.xpath(".//w:t", namespaces=NS):
            text_node.text = ""
    body_headings = {
        "1.1. Background Information", "1.2. Motivation and Objective",
        "1.3. Members and Role Assignments", "1.4. Schedule and Milestones",
        "2.1. Data Acquisition", "2.2. Training Methodology", "2.3. Workflow",
        "2.4. System Design", "3.1. Data Preprocessing",
        "3.2. Exploratory Data Analysis (EDA)", "3.3. Modeling",
        "3.4. User Interface", "3.5. Testing and Improvements",
        "4.1. Accomplishments and Benefits", "4.2. Future Improvements",
    }
    for paragraph in root.xpath("//w:p", namespaces=NS):
        if all_text(paragraph).rstrip() in body_headings:
            ppr = paragraph.find("w:pPr", NS)
            if ppr is None:
                ppr = etree.Element(W + "pPr")
                paragraph.insert(0, ppr)
            if ppr.find("w:keepNext", NS) is None:
                ppr.append(etree.Element(W + "keepNext"))

    # Find each body heading and fill its immediately following empty content control.
    direct = list(body)
    for heading, content in SECTION_CONTENT.items():
        matching_index = None
        for index, element in enumerate(direct):
            if etree.QName(element).localname in ("p", "sdt") and all_text(element).rstrip() == heading:
                matching_index = index
        if matching_index is None:
            raise ValueError(f"Template section not found: {heading}")
        slot = None
        for candidate in direct[matching_index + 1 : matching_index + 4]:
            if etree.QName(candidate).localname == "p" and not all_text(candidate):
                slot = candidate
                break
            if etree.QName(candidate).localname == "sdt" and not all_text(candidate):
                slot = candidate
                break
        if slot is None:
            raise ValueError(f"Empty content control after section not found: {heading}")
        fill_slot(slot, content)

    parts[DOCUMENT_PART] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as result:
        for name, data in parts.items():
            result.writestr(name, data)
    print(OUTPUT)


if __name__ == "__main__":
    main()
