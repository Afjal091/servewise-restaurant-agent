"""Create the ServeWise capstone deck from the supplied workbook's visual system."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent
TEMPLATE = Path("/Users/harshitmittal/Downloads/SIC_GenAI_Ch05_PJT4_Product Marketing Page Brief Workbook.pptx")
OUTPUT = ROOT / "ServeWise_Capstone_Presentation.pptx"

BLUE = RGBColor(25, 61, 176)
BLUE_DARK = RGBColor(19, 48, 141)
PALE_BLUE = RGBColor(232, 237, 252)
INK = RGBColor(30, 36, 43)
MUTED = RGBColor(91, 101, 111)
GREEN = RGBColor(40, 97, 78)
PALE_GREEN = RGBColor(231, 243, 237)
WHITE = RGBColor(255, 255, 255)
GRAY = RGBColor(225, 229, 233)
FONT = "Arial"


def text(slide, x, y, w, h, value, size=16, color=INK, bold=False, align=None, valign=MSO_ANCHOR.TOP):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.03)
    frame.margin_right = Inches(0.03)
    frame.margin_top = Inches(0.02)
    frame.margin_bottom = Inches(0.02)
    frame.vertical_anchor = valign
    for i, line in enumerate(value.split("\n")):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.text = line
        p.space_after = Pt(5)
        if align is not None:
            p.alignment = align
        for run in p.runs:
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color
    return shape


def rect(slide, x, y, w, h, fill, line=None, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line or fill
    if radius:
        shape.adjustments[0] = 0.08
    return shape


def body_slide(prs, number, title, kicker="SERVEWISE  /  GENAI PRODUCT MARKETING"):
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    rect(slide, 0.55, 0.35, 9.75, 0.62, BLUE)
    text(slide, 0.78, 0.44, 9.25, 0.38, title, 21, WHITE, True, valign=MSO_ANCHOR.MIDDLE)
    text(slide, 0.7, 7.08, 7.5, 0.18, kicker, 7.5, MUTED)
    text(slide, 9.55, 7.04, 0.45, 0.22, f"{number:02d}", 9, BLUE, True, PP_ALIGN.RIGHT)
    return slide


def label(slide, x, y, value, color=BLUE):
    return text(slide, x, y, 4.3, 0.25, value.upper(), 9, color, True)


def main():
    prs = Presentation(TEMPLATE)
    # Keep the workbook's page geometry, masters, and cover visual system; drop its sample and blank worksheet pages.
    body_layout = prs.slide_layouts[0]
    for shape in list(body_layout.shapes):
        if shape.has_text_frame and shape.text.strip() in ("Samsung Innovation Campus", "Project Name"):
            shape._element.getparent().remove(shape._element)
    for slide_id in list(prs.slides._sldIdLst)[1:]:
        prs.part.drop_rel(slide_id.rId)
        prs.slides._sldIdLst.remove(slide_id)

    cover = prs.slides[0]
    team_name = None
    for shape in cover.shapes:
        if not shape.has_text_frame:
            continue
        current = shape.text.strip()
        if current == "Your Name":
            team_name = shape
        elif current == "Product Marketing Page Brief Workbook":
            shape.text_frame.text = "ServeWise\nRestaurant Ordering Assistant"
            shape.top = Inches(1.95)
            shape.height = Inches(2.2)
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = FONT
                    run.font.size = Pt(34)
        elif current == "Project 4. Product Marketing":
            shape.text_frame.text = "GenAI Capstone Project  |  28 November 2026  |  Draft"
            shape.top = Inches(1.42)
            shape.height = Inches(0.32)
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = FONT
                    run.font.size = Pt(12)

    if team_name is not None:
        team_name._element.getparent().remove(team_name._element)
    text(cover, 1.6, 4.12, 7.2, 0.35, "[Team or Student Name]", 14, MUTED)

    slide = body_slide(prs, 2, "A clear order, from customer words to total")
    label(slide, 0.85, 1.35, "The service problem")
    text(slide, 0.85, 1.7, 4.15, 1.3, "Short, informal orders can be misheard. A requested quantity may also exceed what a small kitchen has available.", 17)
    rect(slide, 5.22, 1.35, 4.4, 2.02, PALE_BLUE, PALE_BLUE, True)
    label(slide, 5.5, 1.62, "Product concept")
    text(slide, 5.5, 1.98, 3.85, 1.05, "ServeWise lets a customer state one menu order in everyday language, then explains availability and the calculated total.", 16)
    rect(slide, 0.85, 3.75, 8.77, 1.15, PALE_GREEN, PALE_GREEN, True)
    label(slide, 1.1, 4.0, "Promise")
    text(slide, 1.1, 4.32, 8.05, 0.4, "A clearer way to confirm simple takeaway orders.", 20, GREEN, True)
    text(slide, 0.9, 5.35, 8.5, 0.65, "Prototype scope: one dish per session • sample menu and stock • simulated kitchen and serving • no live restaurant connection", 12, MUTED)

    slide = body_slide(prs, 3, "Who ServeWise is designed for")
    rect(slide, 0.85, 1.35, 3.1, 4.8, PALE_BLUE, PALE_BLUE, True)
    label(slide, 1.15, 1.7, "Illustrative persona")
    text(slide, 1.15, 2.12, 2.5, 0.55, "Aarav, 29", 25, BLUE, True)
    text(slide, 1.15, 2.78, 2.45, 0.6, "Independent café owner", 14, MUTED)
    text(slide, 1.15, 3.62, 2.5, 2.0, "Runs a small takeaway counter with a lean team. Wants orders confirmed clearly and stock limits explained without slowing service.", 15)
    label(slide, 4.45, 1.5, "Primary target")
    text(slide, 4.45, 1.85, 5.0, 0.75, "Independent cafés and small takeaway counters handling straightforward menu orders.", 18)
    label(slide, 4.45, 3.0, "Motivations and needs")
    text(slide, 4.45, 3.4, 5.0, 1.65, "• Fewer dish or quantity misunderstandings\n• A simple way to explain limited availability\n• A visible total before service is complete", 15)
    text(slide, 4.45, 5.55, 4.95, 0.55, "Persona is a working assumption, not a research finding.", 11, MUTED)

    slide = body_slide(prs, 4, "Messaging and page structure")
    label(slide, 0.85, 1.35, "Workbook example used as a reference")
    text(slide, 0.85, 1.7, 8.8, 0.7, "The supplied brief workbook models a clear benefit-led headline, scannable product value, and a direct CTA. ServeWise adapts that structure for restaurant ordering.", 14)
    rect(slide, 0.85, 2.68, 2.72, 1.32, PALE_BLUE, PALE_BLUE, True)
    text(slide, 1.1, 2.95, 2.18, 0.8, "Say it your way\nNatural-language order", 16, BLUE, True)
    rect(slide, 3.83, 2.68, 2.72, 1.32, PALE_GREEN, PALE_GREEN, True)
    text(slide, 4.08, 2.95, 2.18, 0.8, "Know what's available\nStock is explained", 16, GREEN, True)
    rect(slide, 6.8, 2.68, 2.82, 1.32, PALE_BLUE, PALE_BLUE, True)
    text(slide, 7.05, 2.95, 2.28, 0.8, "See a clear total\nPython calculates bill", 16, BLUE, True)
    label(slide, 0.85, 4.45, "Main page message")
    text(slide, 0.85, 4.8, 8.8, 0.55, "Good service starts with getting the order right.", 21, INK, True)
    label(slide, 0.85, 5.6, "Call to action")
    text(slide, 2.05, 5.57, 6.9, 0.4, "Explore the product and try a demo order → product detail page", 14, BLUE, True)

    slide = body_slide(prs, 5, "Main promotional page  |  layout preview")
    text(slide, 8.4, 1.18, 1.25, 0.2, "PAGE PREVIEW", 8, MUTED, True, PP_ALIGN.RIGHT)
    rect(slide, 0.85, 1.55, 8.75, 3.65, RGBColor(246, 248, 247), GRAY, True)
    rect(slide, 1.1, 1.82, 8.25, 2.5, GREEN, GREEN, True)
    label(slide, 1.45, 2.18, "A clearer way to take the next order", RGBColor(172, 215, 189))
    text(slide, 1.45, 2.55, 6.6, 0.88, "Good service starts with\ngetting the order right.", 23, WHITE, True)
    text(slide, 1.45, 3.6, 6.65, 0.5, "A conversational ordering concept for small restaurants.", 12, RGBColor(224, 238, 231))
    rect(slide, 7.65, 4.55, 1.35, 0.38, BLUE, BLUE, True)
    text(slide, 7.75, 4.61, 1.15, 0.2, "TRY DEMO →", 8, WHITE, True, PP_ALIGN.CENTER)
    text(slide, 0.95, 5.55, 8.5, 0.8, "Below the hero: three product benefits, the order workflow, an illustrative café-owner persona, and a clear statement of prototype limits.", 14)
    text(slide, 0.95, 6.45, 8.4, 0.28, "Schematic of the refreshed landing-page layout; this is not a browser capture.", 9, MUTED)

    slide = body_slide(prs, 6, "Product detail page  |  CTA destination")
    text(slide, 8.4, 1.18, 1.25, 0.2, "PAGE PREVIEW", 8, MUTED, True, PP_ALIGN.RIGHT)
    label(slide, 0.85, 1.42, "Product explanation")
    text(slide, 0.85, 1.78, 4.05, 0.58, "One clear order, from request to total.", 19, BLUE, True)
    text(slide, 0.85, 2.55, 4.0, 1.25, "Features: natural-language intent extraction, sample menu and stock checks, partial-quantity recovery, bounded retries, and an application-calculated receipt.", 14)
    label(slide, 0.85, 4.2, "Demo CTA")
    text(slide, 0.85, 4.55, 3.95, 0.85, "Try the assistant\nPlace a sample order in your own words.", 15, GREEN, True)
    rect(slide, 5.15, 1.48, 4.48, 4.55, RGBColor(249, 250, 251), GRAY, True)
    text(slide, 5.48, 1.78, 3.8, 0.4, "ServeWise order chat", 16, BLUE, True)
    rect(slide, 5.48, 2.42, 3.72, 0.72, PALE_BLUE, PALE_BLUE, True)
    text(slide, 5.68, 2.56, 3.3, 0.42, "Can I have ten masala dosas?", 12)
    text(slide, 5.68, 3.36, 3.45, 0.95, "Sample stock is 2. Accept 2 or choose another dish.", 12, INK)
    rect(slide, 5.48, 4.58, 3.72, 0.72, PALE_GREEN, PALE_GREEN, True)
    text(slide, 5.68, 4.72, 3.3, 0.42, "Yes, two is fine.", 12)
    text(slide, 5.48, 5.55, 3.7, 0.25, "Expected interaction example; live output not captured yet.", 8.5, MUTED)
    text(slide, 0.85, 5.68, 3.9, 0.7, "The CTA is intended to open this product page and expose the interactive order prototype.", 11, MUTED)

    slide = body_slide(prs, 7, "How GenAI fits the product")
    label(slide, 0.85, 1.35, "Order workflow")
    flow = [
        (0.85, "Customer\nmessage", PALE_BLUE, BLUE),
        (2.6, "LLM extracts\nintent", PALE_GREEN, GREEN),
        (4.35, "Python checks\nmenu and stock", PALE_BLUE, BLUE),
        (6.1, "LangGraph routes\nretries", PALE_GREEN, GREEN),
        (7.85, "Python returns\nreceipt", PALE_BLUE, BLUE),
    ]
    for x, caption, fill, ink in flow:
        rect(slide, x, 1.85, 1.48, 1.05, fill, fill, True)
        text(slide, x + 0.1, 2.1, 1.28, 0.55, caption, 11, ink, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    for x in [2.34, 4.09, 5.84, 7.59]:
        text(slide, x, 2.13, 0.22, 0.45, "→", 19, BLUE, True, PP_ALIGN.CENTER)
    rect(slide, 0.85, 3.32, 4.25, 2.2, PALE_BLUE, PALE_BLUE, True)
    label(slide, 1.12, 3.62, "GenAI use")
    text(slide, 1.12, 3.98, 3.7, 1.2, "Groq-hosted openai/gpt-oss-120b is the default runtime model for structured extraction of intent, dish, and quantity. ChatGPT/Codex assisted with code and draft materials.", 12)
    rect(slide, 5.4, 3.32, 4.22, 2.2, PALE_GREEN, PALE_GREEN, True)
    label(slide, 5.68, 3.62, "Human and application control", GREEN)
    text(slide, 5.68, 3.98, 3.65, 1.2, "Python owns menu matching, stock, retry limits, and arithmetic. The model cannot change prices, place a real order, or authorize payment.", 12)
    text(slide, 0.9, 6.0, 8.6, 0.5, "No retrieval, fine-tuning, or external data source is used in this version.", 11, MUTED)

    slide = body_slide(prs, 8, "Current status and demo plan")
    label(slide, 0.85, 1.35, "Built in this draft")
    text(slide, 0.85, 1.72, 4.15, 1.75, "• Two-page product-marketing site\n• Customer persona and product message\n• LangGraph order workflow\n• Sample menu, partial stock, retry scenarios\n• Four offline workflow checks pass", 14)
    label(slide, 5.35, 1.35, "Complete before submission")
    text(slide, 5.35, 1.72, 4.25, 1.75, "• Add team and member names\n• Configure the Groq API key\n• Run and observe the app flow\n• Capture real screenshots and record the video\n• Update report with actual outcomes", 14)
    rect(slide, 0.85, 4.05, 8.78, 1.38, PALE_BLUE, PALE_BLUE, True)
    label(slide, 1.15, 4.3, "Video walkthrough order")
    text(slide, 1.15, 4.65, 8.0, 0.55, "Landing page → persona and message → product CTA → normal order → partial stock → explain limits", 14, BLUE, True)
    text(slide, 0.9, 5.85, 8.5, 0.75, "Status note: landing and product pages launch locally; four offline flow checks pass. Live AI orders still need a Groq API key. Previews are schematic, not browser captures.", 11, MUTED)

    prs.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
