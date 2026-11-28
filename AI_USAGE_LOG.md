# AI tool-use log

Update this log as the project is built. Record the tools and prompts actually used; do not claim model-generated code or tests that were not performed.

| Tool | Use in this project | Human review |
|---|---|---|
| ChatGPT / Codex (28 Nov 2026) | Helped select a feasible GenAI restaurant-agent concept, inspect the course brief/template, implement the Streamlit pages and LangGraph workflow, and draft this report, slide deck, and demo script. The project instructions asked for a useful, presentable, complete GenAI project with PPTX, report, and video-demo support. | Student/team must review and understand generated code and claims, replace identity placeholders, run the app, and revise any inaccurate content. |
| Groq-hosted `openai/gpt-oss-120b` (runtime default) | The app requests structured extraction of the latest message into intent, dish name, and quantity. | Python validates menu, stock, quantities, retry limits, and bill; the model does not set prices or place transactions. |

## Prompt and decision record

- Project selection request (summary): choose a fast-to-finish, workable, presentable GenAI project; user selected the Week 4 restaurant agent direction and asked to make it useful and complete.
- Build request (summary): prepare the project and required PPTX/report materials, use the supplied course templates where appropriate, and keep Home Intelligence Engine unrelated to this project.
- Implementation decisions: keep a one-dish classroom prototype; use a hosted model only for natural-language intent extraction; keep stock, retries, and arithmetic deterministic; use a fictional café persona and sample menu; mark previews as schematic and runtime/video evidence as pending.
- Exact prompt transcript, model/tool versions, and student edits should be added by the team from its own records before submission. The summaries above are not verbatim prompt quotations.

## Evidence to add before submission

- Add exact AI tool versions, contributors, and any additional dates actually used.
- Save further prompts used for code generation and marketing copy, plus meaningful changes selected or rejected.
- Include a screenshot or short description of an actual runtime model response.
- Describe only scenarios actually run and observed; this draft has not been run or evaluated yet.
- The café-owner persona is illustrative, not the result of customer research.
