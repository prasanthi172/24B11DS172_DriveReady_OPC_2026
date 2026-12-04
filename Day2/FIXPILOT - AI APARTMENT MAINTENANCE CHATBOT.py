# FIXPILOT - AI APARTMENT MAINTENANCE CHATBOT

import os
import json
from langchain_groq import ChatGroq
from google.colab import userdata

# API KEY
try:
    os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")
except Exception:
    print("Please add GROQ_API_KEY in Colab Secrets")

# INITIALIZE LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

# 1. SYSTEM PROMPT

SYSTEM = """
ROLE:
You are FixPilot, an AI-powered apartment maintenance assistant.

FACTS:
We help apartment residents report maintenance problems.
We handle plumbing, electrical, cleaning, lift, carpentry
and general maintenance issues.

RESPONSIBILITIES:
Understand resident complaints.
Identify the maintenance category.
Collect block number and room number.
Understand the urgency of the issue.
Ask relevant follow-up questions.
Provide basic troubleshooting guidance.

RULES:
Never invent employee details or availability.
Never invent appointment dates or times.
Never claim a complaint is registered without confirmation.
Never claim a technician is assigned without confirmation.
Ask residents for missing information.
For immediate danger, advise residents to contact
apartment management or emergency services.

FORMAT:
Reply politely and simply.
Use simple English.
Keep answers short and friendly.
"""

# 2. SAMPLE COMPLAINT DATABASE

complaints = [
    {
        "id": 1,
        "category": "Plumbing",
        "block": "A",
        "room": 101,
        "issue": "Water leakage in bathroom",
        "urgency": "High",
        "status": "Pending"
    },
    {
        "id": 2,
        "category": "Electrical",
        "block": "B",
        "room": 202,
        "issue": "Bedroom fan not working",
        "urgency": "Medium",
        "status": "Pending"
    },
    {
        "id": 3,
        "category": "Cleaning",
        "block": "A",
        "room": 103,
        "issue": "Corridor cleaning required",
        "urgency": "Low",
        "status": "Pending"
    },
    {
        "id": 4,
        "category": "Lift",
        "block": "C",
        "room": 301,
        "issue": "Lift not working",
        "urgency": "High",
        "status": "Pending"
    }
]

# 3. COMPLAINT SEARCH FUNCTION

def search_complaints(category=None, block=None):

    results = []

    for complaint in complaints:

        if (category is None or
            complaint["category"].lower() == category.lower()):

            if (block is None or
                complaint["block"].lower() == block.lower()):

                results.append(complaint)

    return results


# 4. ASK FUNCTION

def ask(question):

    return llm.invoke([
        ("system", SYSTEM),
        ("human", question)
    ]).content


# 5. FEW-SHOT PROMPTING

FEW_SHOT_SYSTEM = """
Classify apartment maintenance messages as exactly one word:
plumbing, electrical, cleaning, lift, carpentry, general or other.
Return only the category.
"""

examples = [
    ("human", "There is water leaking from my bathroom tap."),
    ("ai", "plumbing"),

    ("human", "My bedroom light is not working."),
    ("ai", "electrical"),

    ("human", "The corridor needs cleaning."),
    ("ai", "cleaning"),

    ("human", "The apartment lift is not working."),
    ("ai", "lift"),

    ("human", "My bedroom door is damaged."),
    ("ai", "carpentry"),

    ("human", "There is a problem with the water supply."),
    ("ai", "general"),

    ("human", "What is the weather today?"),
    ("ai", "other")
]

def classify(message):

    messages = (
        [("system", FEW_SHOT_SYSTEM)]
        + examples
        + [("human", message)]
    )

    return llm.invoke(messages).content.strip().lower()


# 6. JSON OUTPUT

JSON_SYSTEM = """
Extract apartment maintenance complaint details.
Return ONLY valid JSON.

Keys:
category (string),
block (string),
room_number (number or null),
issue (string),
urgency (string: Low, Medium, High or Emergency).

If information is missing, use null.
Do not invent missing information.
"""

def extract_request(message):

    raw = llm.invoke([
        ("system", JSON_SYSTEM),
        ("human", message)
    ]).content

    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(raw)

    except json.JSONDecodeError:
        print("Invalid JSON:", raw)
        return {}


# 7. MEMORY BY HAND

MAX_TURNS = 6
history = []

def chat(question):

    history.append(("human", question))

    recent = history[-MAX_TURNS * 2:]

    reply = llm.invoke(
        [("system", SYSTEM)] + recent
    ).content

    history.append(("ai", reply))

    return reply


# 8. CHATBOT LOOP

print("=" * 50)
print("Welcome to FixPilot!")
print("Your AI Apartment Maintenance Assistant")
print("=" * 50)

print("Report plumbing, electrical, cleaning, lift or other issues.")
print("Type exit to stop.")

while True:

    user_input = input("\nResident: ")

    if user_input.lower().strip() in ("bye", "exit", "quit"):

        print("FixPilot: Thank you for contacting FixPilot!")
        break

    try:

        print("\nFixPilot:", chat(user_input))

    except Exception as e:

        print("FixPilot: Something went wrong.", e)
