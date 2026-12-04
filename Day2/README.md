# Day 2: FixPilot – Intelligent Maintenance Helpdesk Chatbot

## Goal

Learn how to control an LLM using a well-designed system prompt, and add few-shot examples, JSON output, and simple conversation memory. The topic is a **FixPilot Apartment Maintenance Assistant**.

## What this notebook covers

| Section | What it shows |
|---|---|
| System prompt | Defines the AI assistant's Role, Responsibilities, Rules and Response Format for apartment maintenance. |
| `ask()` function | Sends resident questions to the LLM using a system prompt. |
| Few-shot prompting | Classifies resident messages as `plumbing`, `electrical`, `cleaning`, `lift`, `carpentry`, `general` or `other` using example pairs. |
| JSON output | Extracts complaint details such as block, room number, issue description, category and urgency into JSON and parses them using `json.loads`, with a `JSONDecodeError` fallback. |
| Python basics | Uses dictionaries with `.get()`, type hints, docstrings and `try/except`. |
| Memory by hand | Stores the last `MAX_TURNS = 6` conversation turns and creates a chat loop that stops on `bye`, `exit` or `quit`. |

## Key ideas

- Without clear responsibilities, the chatbot may misunderstand maintenance complaints.
- Without rules, the chatbot may invent technician availability or appointment confirmations.
- Without a response format, answers may become too long.
- Few-shot prompting provides examples of how to classify complaints. It does not train the model.
- Valid JSON uses double quotes and lowercase `true` and `false`.
- Conversation history helps FixPilot remember resident details and previously reported issues.
- Longer conversation history uses more tokens, so history is capped.
- Memory helps the chatbot maintain context across multiple messages.

## Try these questions

- There is water leakage in my bathroom.
- My bedroom fan is not working.
- The apartment lift has stopped working.
- My budget is not relevant; I need an urgent electrical repair.
- Hi, my name is Ravi. Later ask: What is my name? (memory test)
- I live in Block A, Room 204. Later ask: Which room do I live in?

## How to run

1. Get a free API key at https://console.groq.com/keys
2. In Google Colab, open **Secrets** (key icon).
3. Add `GROQ_API_KEY` and enable **Notebook access**.
4. Install the required packages.
5. Run the notebook cells in order.
6. Test the chatbot with different apartment maintenance complaints.
7. Type `bye` to stop the interactive chat.

## Files

- `Day02.ipynb` – FixPilot Intelligent Maintenance Helpdesk Chatbot.
- `README.md` – Project overview and instructions.

## Expected Output

An intelligent apartment maintenance chatbot that understands resident complaints, classifies maintenance issues, extracts complaint details in JSON format, remembers previous conversation details, and asks relevant follow-up questions.

**Note:** At this stage, FixPilot uses manually managed conversation memory. Actual complaint registration, MongoDB integration, employee assignment and appointment scheduling will be developed in future stages.
