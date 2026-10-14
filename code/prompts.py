# Define all prompt templates
BASE_PROMPTS = {
    'system': """As an expert system for classifying software requirements, your job is to carefully review each requirement and place it into one of these two classes:

Functional
Non-functional""",
    
    'user': """Definitions:

Functional: "{functional_def}"
Non-functional: "{non_functional_def}"

Examples:
Functional:
- The system shall allow modification of the display.
- The system shall offer a display of all the Events in the exercise.

Non-functional:
- 90% of untrained realtors shall be able to install the product without instructions.
- The product is expected to run on Windows CE and Palm operating systems.

Requirement: "{text}"

Using the Definitions above, classify the requirement and provide the final label in the format: "Label: [Your Class Label Here]".""",
    
}
# Traceability link recovery (HLR -> LLR), same skeleton as BASE_PROMPTS; LiSSA/KISS pair framing.
# Ends with "Answer with the label only." (not in BASE_PROMPTS): without it some models reason at length
# before the label on this task, making the run ~5x longer (pilot 2026-10-01, option B).
TRACE_PROMPTS = {
    'system': """As an expert system for requirements traceability, your job is to carefully review a pair of software requirements — a high-level requirement (HLR) and a low-level requirement (LLR) — and determine whether they are related by a traceability link.

Link
No-link""",

    'user': """Definitions:

Link: "{trace_def}"
No-link: "{no_trace_def}"

Examples:
Link:
- HLR: '''{example_hlr_pos}'''
  LLR: '''{example_llr_pos}'''

No-link:
- HLR: '''{example_hlr_neg}'''
  LLR: '''{example_llr_neg}'''

HLR: '''{source_text}'''
LLR: '''{target_text}'''

Using the Definitions above, determine whether the HLR and LLR are related by a traceability link and provide the final label in the format: "Label: [Your Class Label Here]". Answer with the label only.""",

}
