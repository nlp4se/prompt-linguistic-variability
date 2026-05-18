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