# Day 3: FixPilot – Apartment Maintenance AI Assistant with LangChain

## Goal

Rebuild the FixPilot chatbot using LangChain building blocks. Connect Google Gemini, create a reusable prompt template, add conversation memory, test the assistant with real apartment maintenance complaints, and get a first look at an AI agent.

## What this notebook covers

| Section | What it shows |
|---|---|
| Setup | `ChatGoogleGenerativeAI` using a Gemini API key from Colab Secrets. |
| Prompt template | `ChatPromptTemplate` with assistant role, maintenance responsibilities and rules. |
| Memory | `MessagesPlaceholder("history")` and `RunnableWithMessageHistory` to remember previous resident messages. |
| Chain | Connects the prompt, Gemini model and output parser using LangChain. |
| Retry | Retries Gemini requests when the service is busy or rate-limited. |
| Tests | 10 apartment maintenance questions stored in `tests.csv`. |
| Improve | Change one system prompt instruction and compare test results. |
| Temperature | Run the same complaint twice with temperature 1.0 and compare responses. |
| Agent sneak peek | Introduces `create_agent()` with an empty tools list to understand the basic agent structure. |
| Python practice | `classify_complaint()` and `check_urgency()` functions. |

## Project structure

```text
FixPilot/
│
├── README.md
├── Day03.ipynb
└── tests.csv
```

## Requirements

- Python
- Google Colab
- Gemini API key
- LangChain
- Google Generative AI integration

## How to run

1. Open Google AI Studio: https://aistudio.google.com/apikey
2. Create a Gemini API key.
3. Open your notebook in Google Colab.
4. Click the **Secrets** key icon.
5. Add a secret named `GEMINI_API_KEY`.
6. Paste your Gemini API key and enable Notebook access.
7. Run the installation and setup cells.
8. Run the remaining cells in order.
9. Keep `tests.csv` in the same folder as the notebook, or run the cell that creates it.
10. Run the tests and compare the results.

## Key concepts

- **Prompt template:** A reusable message format with placeholders for resident questions and conversation history.
- **Memory:** Stores previous messages so FixPilot can remember resident details and earlier complaints.
- **Chain:** Connects the prompt, language model and output parser.
- **Retry:** Tries a request again when Gemini is temporarily unavailable.
- **Agent:** An AI system that can decide what action to take using tools.
- **Temperature:** Controls how varied or creative the model's responses may be.
- **Conversation testing:** Evaluates whether FixPilot correctly understands different maintenance complaints.

## Important note

This Day 3 version answers using the maintenance instructions included in its prompt. It does not yet register complaints in MongoDB, check real employee availability, assign technicians or book appointments.

Those capabilities will be added later through tools and backend integrations.

## Results

Fill this table after running the notebook.

| Run | What changed | Tests passed |
|---|---|---|
| Baseline | Original prompt | __ / 10 |
| After my one change | Improved prompt | __ / 10 |
| Temperature 1.0, run 1 | First response | Not scored |
| Temperature 1.0, run 2 | Second response | Not scored |

## Learning outcome

By completing Day 3, you will understand how to build a conversational maintenance assistant with LangChain, use Gemini as
