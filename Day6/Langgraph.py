
# ============================================================
# DAY 6 - FIXPILOT AI AGENT
# LANGGRAPH WORKFLOW + FAQ AGENT + COMPLAINT AGENT
# ============================================================

!pip install -q -U langchain langchain-groq langgraph chromadb

import os
import uuid
import chromadb

from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from google.colab import userdata
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.graph import StateGraph, START, END
from IPython.display import Image, display


# ------------------------------------------------------------
# 1. GROQ API KEY
# ------------------------------------------------------------

try:
    os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")
except Exception:
    raise ValueError(
        "Please add GROQ_API_KEY to Google Colab Secrets."
    )

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)


# ------------------------------------------------------------
# 2. SAMPLE COMPLAINT DATABASE
# ------------------------------------------------------------

complaints = [
    {
        "complaint_id": "FP101",
        "resident_name": "Ravi",
        "block": "A",
        "room_number": "101",
        "category": "Plumbing",
        "issue_description": "Bathroom water leakage",
        "urgency": "High",
        "status": "Pending"
    },
    {
        "complaint_id": "FP102",
        "resident_name": "Priya",
        "block": "B",
        "room_number": "202",
        "category": "Electrical",
        "issue_description": "Ceiling fan not working",
        "urgency": "Medium",
        "status": "Pending"
    },
    {
        "complaint_id": "FP103",
        "resident_name": "Arun",
        "block": "A",
        "room_number": "103",
        "category": "Cleaning",
        "issue_description": "Corridor cleaning required",
        "urgency": "Low",
        "status": "Resolved"
    },
    {
        "complaint_id": "FP104",
        "resident_name": "Sneha",
        "block": "C",
        "room_number": "301",
        "category": "Lift",
        "issue_description": "Lift not working",
        "urgency": "High",
        "status": "Pending"
    },
    {
        "complaint_id": "FP105",
        "resident_name": "Kiran",
        "block": "B",
        "room_number": "205",
        "category": "Carpentry",
        "issue_description": "Main door damaged",
        "urgency": "Medium",
        "status": "In Progress"
    }
]


# ------------------------------------------------------------
# 3. FIXPILOT FAQ KNOWLEDGE BASE
# ------------------------------------------------------------

FAQS = {
    "report_complaint":
        "Residents can report maintenance complaints through FixPilot. "
        "They should provide their name, block, room number and issue details.",

    "complaint_categories":
        "FixPilot supports Plumbing, Electrical, Cleaning, Lift, "
        "Carpentry and General maintenance complaints.",

    "complaint_status":
        "Complaint statuses include Pending, In Progress and Resolved.",

    "urgency":
        "High urgency is for serious problems requiring quick attention. "
        "Medium urgency is for problems that need attention but are not "
        "immediately dangerous. Low urgency is for minor maintenance issues.",

    "complaint_id":
        "Each saved demo complaint receives a unique complaint ID "
        "beginning with FP.",

    "complaint_tracking":
        "Residents can use their complaint ID to search for the current "
        "status of a complaint in the demo database.",

    "technician_assignment":
        "Technician assignment is not connected in this demonstration. "
        "FixPilot cannot confirm a real employee assignment.",

    "appointment":
        "Real technician availability and appointment scheduling are "
        "not connected in this demonstration.",

    "confirmation":
        "FixPilot should read back complaint details and obtain explicit "
        "resident confirmation before saving a complaint.",

    "emergency":
        "For emergencies such as fire, electrical danger, gas leaks or "
        "situations involving immediate risk, residents should contact "
        "apartment management and the appropriate emergency services.",

    "plumbing":
        "Plumbing complaints include water leakage, blocked drains, "
        "tap problems and bathroom pipe issues.",

    "electrical":
        "Electrical complaints include faulty lights, non-working fans, "
        "switch problems and power-related maintenance issues.",

    "cleaning":
        "Cleaning complaints include corridor cleaning, garbage removal "
        "and common-area cleaning.",

    "lift":
        "Lift complaints include lift breakdowns and lift maintenance issues.",

    "carpentry":
        "Carpentry complaints include damaged doors, locks, cupboards "
        "and other wooden fixtures.",

    "data":
        "The complaints in this demonstration are sample records. "
        "They are stored in the current Python notebook session."
}


# ------------------------------------------------------------
# 4. CREATE CHROMADB FAQ COLLECTION
# ------------------------------------------------------------

chroma_client = chromadb.Client()

faq_collection = chroma_client.get_or_create_collection(
    name="fixpilot_maintenance_faq"
)

faq_collection.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values())
)

print("FAQ records stored:", faq_collection.count())


# ------------------------------------------------------------
# 5. COMPLAINT STORAGE AND PYDANTIC MODEL
# ------------------------------------------------------------

class MaintenanceComplaint(BaseModel):
    resident_name: str
    block: str
    room_number: str
    category: str
    issue_description: str
    urgency: str


# ------------------------------------------------------------
# 6. COMPLAINT TOOLS
# ------------------------------------------------------------

@tool
def get_complaint(complaint_id: str) -> str:
    """Get a maintenance complaint using its complaint ID."""

    for complaint in complaints:
        if complaint["complaint_id"].lower() == complaint_id.lower():
            return str(complaint)

    return "Complaint ID not found in the demo database."


@tool
def search_complaints(
    block: str = "",
    room_number: str = "",
    category: str = "",
    urgency: str = "",
    status: str = ""
) -> str:
    """Search demo maintenance complaints by block, room number,
    category, urgency or complaint status."""

    results = []

    for complaint in complaints:

        if block and complaint["block"].lower() != block.lower():
            continue

        if room_number and complaint["room_number"].lower() != room_number.lower():
            continue

        if category and complaint["category"].lower() != category.lower():
            continue

        if urgency and complaint["urgency"].lower() != urgency.lower():
            continue

        if status and complaint["status"].lower() != status.lower():
            continue

        results.append(complaint)

    if not results:
        return "No matching complaints found in the demo database."

    return str(results)


@tool
def log_complaint(
    resident_name: str,
    block: str,
    room_number: str,
    category: str,
    issue_description: str,
    urgency: str,
    confirmed: bool = False
) -> str:
    """Save a maintenance complaint only after the resident
    explicitly confirms the complaint details."""

    if confirmed is not True:
        return "Please get explicit resident confirmation before saving."

    if not all([
        resident_name.strip(),
        block.strip(),
        room_number.strip(),
        category.strip(),
        issue_description.strip(),
        urgency.strip()
    ]):
        return "All complaint details are required."

    try:
        complaint_data = MaintenanceComplaint(
            resident_name=resident_name,
            block=block,
            room_number=room_number,
            category=category,
            issue_description=issue_description,
            urgency=urgency
        )
    except Exception as e:
        return f"Invalid complaint details: {str(e)}"

    complaint_id = "FP" + uuid.uuid4().hex[:6].upper()

    new_complaint = {
        "complaint_id": complaint_id,
        **complaint_data.model_dump(),
        "status": "Pending"
    }

    complaints.append(new_complaint)

    return (
        f"Demo complaint saved successfully. "
        f"Complaint ID: {complaint_id}. "
        f"Status: Pending. "
        f"No technician assignment or appointment has been confirmed."
    )


@tool
def search_faq(question: str) -> str:
    """Search FixPilot FAQs about maintenance complaints,
    categories, urgency, tracking, technicians and appointments."""

    result = faq_collection.query(
        query_texts=[question],
        n_results=3
    )

    documents = result["documents"][0]

    if not documents:
        return "NO_MATCH"

    return "\n".join(documents)


# ------------------------------------------------------------
# 7. INTENT CLASSIFIER USING PYDANTIC
# ------------------------------------------------------------

class IntentResult(BaseModel):
    intent: Literal["complaint", "faq", "other"] = Field(
        description=(
            "complaint = resident wants to report, register or track "
            "a maintenance complaint; "
            "faq = resident asks about FixPilot or maintenance information; "
            "other = greetings or unrelated questions"
        )
    )

classifier = llm.with_structured_output(IntentResult)


# ------------------------------------------------------------
# 8. FAQ AGENT
# ------------------------------------------------------------

FAQ_PROMPT = """
You are the FAQ Assistant for FixPilot, an apartment maintenance AI agent.

Help residents understand apartment maintenance services.

Available tools:
- search_faq: Search the FixPilot FAQ knowledge base.
- get_complaint: Find a complaint using its complaint ID.
- search_complaints: Search complaints using block, room number,
  category, urgency or status.

Rules:
- Use tools to answer questions about complaint records and policies.
- Never invent complaint details or complaint IDs.
- Clearly say when information is unavailable.
- Sample complaints are demonstration records.
- Do not claim that a technician has been assigned.
- Do not claim that an appointment has been confirmed.
- For emergencies, advise residents to contact apartment management
  and appropriate emergency services.
- Keep answers simple, friendly and clear.
- If the resident speaks Telugu, respond in Telugu.
"""


faq_agent = create_agent(
    model=llm,
    tools=[
        search_faq,
        get_complaint,
        search_complaints
    ],
    system_prompt=FAQ_PROMPT
)


# ------------------------------------------------------------
# 9. COMPLAINT AGENT
# ------------------------------------------------------------

COMPLAINT_PROMPT = """
You are the Complaint Assistant for FixPilot.

Your job is to help apartment residents report and track
maintenance complaints.

Collect these details when registering a complaint:
1. Resident name
2. Block
3. Room number
4. Complaint category
5. Issue description
6. Urgency

Available categories:
- Plumbing
- Electrical
- Cleaning
- Lift
- Carpentry
- General

Available tools:
- get_complaint
- search_complaints
- log_complaint

Rules:
- If a resident gives a complaint ID, use get_complaint.
- Use search_complaints when a resident asks to find complaints.
- Ask for missing details before preparing a new complaint.
- Read back all complaint details before saving.
- Never call log_complaint until the resident explicitly confirms.
- Pass confirmed=True only after clear confirmation from the resident.
- If the resident has not confirmed, do not save the complaint.
- After saving, share the generated complaint ID and Pending status.
- Never claim that an employee has been assigned.
- Never invent technician availability or appointment times.
- Keep replies friendly and under 80 words.
- If the resident speaks Telugu, respond in Telugu.
- For emergencies, advise the resident to contact management
  and appropriate emergency services immediately.
"""


complaint_agent = create_agent(
    model=llm,
    tools=[
        get_complaint,
        search_complaints,
        log_complaint
    ],
    system_prompt=COMPLAINT_PROMPT
)


# ------------------------------------------------------------
# 10. LANGGRAPH STATE
# ------------------------------------------------------------

class FixPilotState(TypedDict):
    message: str
    context: str
    intent: str
    reply: str


# ------------------------------------------------------------
# 11. LANGGRAPH NODES
# ------------------------------------------------------------

def classify(state: FixPilotState) -> dict:

    context = state.get("context") or state["message"]

    result = classifier.invoke(context)

    return {
        "intent": result.intent
    }


def ask_agent(agent, message: str) -> str:

    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": message
            }
        ]
    })

    return result["messages"][-1].content


def answer_faq(state: FixPilotState) -> dict:

    context = state.get("context") or state["message"]

    reply = ask_agent(
        faq_agent,
        context
    )

    return {
        "reply": reply
    }


def handle_complaint(state: FixPilotState) -> dict:

    context = state.get("context") or state["message"]

    reply = ask_agent(
        complaint_agent,
        context
    )

    return {
        "reply": reply
    }


def other(state: FixPilotState) -> dict:

    return {
        "reply": (
            "Welcome to FixPilot! I can help you report and track "
            "apartment maintenance complaints, and answer maintenance "
            "questions. How can I help you?"
        )
    }


# ------------------------------------------------------------
# 12. CONDITIONAL ROUTER
# ------------------------------------------------------------

def route(state: FixPilotState) -> str:
    return state["intent"]


builder = StateGraph(FixPilotState)

builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("complaint", handle_complaint)
builder.add_node("other", other)

builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route,
    {
        "complaint": "complaint",
        "faq": "faq",
        "other": "other"
    }
)

builder.add_edge("faq", END)
builder.add_edge("complaint", END)
builder.add_edge("other", END)

graph = builder.compile()

print("FixPilot LangGraph Router created!")


# ------------------------------------------------------------
# 13. VIEW THE LANGGRAPH WORKFLOW
# ------------------------------------------------------------

try:
    display(
        Image(graph.get_graph().draw_mermaid_png())
    )
except Exception as e:
    print("Graph visualization could not be displayed:", e)

print("""
FixPilot Workflow:

START
  |
CLASSIFY INTENT
  |
  |------ FAQ ------> FAQ AGENT --------|
  |                                     |
  |------ COMPLAINT -> COMPLAINT AGENT -|--> END
  |                                     |
  |------ OTHER ----> OTHER NODE -------|
""")


# ------------------------------------------------------------
# 14. TEST THE ROUTER
# ------------------------------------------------------------

tests = [
    "What types of maintenance complaints can I report?",
    "What is the status of complaint FP101?",
    "I am Ravi from Block A, room 101. My bathroom has water leakage.",
    "Good morning!",
    "Who won the cricket match?"
]

for msg in tests:

    print("\n" + "=" * 60)
    print("Resident:", msg)
    print("Workflow:")

    for step in graph.stream(
        {
            "message": msg,
            "context": msg
        },
        stream_mode="updates"
    ):
        print(step)


# ------------------------------------------------------------
# 15. VIEW SAVED DEMO COMPLAINTS
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("SAVED FIXPILOT DEMO COMPLAINTS")

for complaint in complaints:
    print(complaint)

print("\nTotal complaints:", len(complaints))


# ------------------------------------------------------------
# 16. INTERACTIVE FIXPILOT CHAT
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("FIXPILOT - APARTMENT MAINTENANCE AI ASSISTANT")
print("Type 'exit' to stop.")

conversation = []

while True:

    message = input("\nResident: ").strip()

    if message.lower() == "exit":
        print("Thank you for using FixPilot!")
        break

    if not message:
        print("Please enter a message.")
        continue

    conversation.append("Resident: " + message)

    context = "\n".join(conversation)

    result = graph.invoke({
        "message": message,
        "context": context
    })

    reply = result["reply"]

    print("\nFixPilot:", reply)
    print("Selected route:", result["intent"])

    conversation.append("FixPilot: " + str(reply))
