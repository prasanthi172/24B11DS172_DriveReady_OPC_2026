
# ============================================================
# DAY 4 - FIXPILOT AI AGENT
# LangChain + Groq + Pydantic + Google Sheets
# ============================================================

# 1. INSTALL REQUIRED LIBRARIES
!pip install -q -U langchain langchain-groq gspread

import os
import json
import uuid
import gspread
import google.auth

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ValidationError

from google.colab import auth, userdata
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage


# ============================================================
# 2. GROQ API CONNECTION
# ============================================================

GROQ_API_KEY = userdata.get("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("Please add GROQ_API_KEY in Google Colab Secrets.")

os.environ["GROQ_API_KEY"] = GROQ_API_KEY

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

print("Groq connection successful!")


# ============================================================
# 3. GOOGLE SHEETS CONNECTION
# ============================================================

print("Connecting to Google Sheets...")

auth.authenticate_user()

credentials, project = google.auth.default()
gc = gspread.authorize(credentials)

SHEET_NAME = "FixPilot Maintenance Complaints"

try:
    sh = gc.open(SHEET_NAME)
    print("Existing Google Sheet opened.")

except gspread.exceptions.SpreadsheetNotFound:
    sh = gc.create(SHEET_NAME)
    print("New Google Sheet created.")

ws = sh.sheet1

headers = [
    "Complaint ID",
    "Date",
    "Resident Name",
    "Block",
    "Room Number",
    "Category",
    "Issue Description",
    "Urgency",
    "Status"
]

if not ws.get_all_values():
    ws.append_row(headers)

print("Google Sheets connected successfully!")
print("Sheet URL:", sh.url)


# ============================================================
# 4. SAMPLE MAINTENANCE COMPLAINT DATABASE
# ============================================================

complaints = [
    {
        "complaint_id": "FP101",
        "resident_name": "Ravi",
        "block": "A",
        "room_number": "101",
        "category": "Plumbing",
        "issue": "Water leakage in bathroom",
        "urgency": "High",
        "status": "Pending"
    },
    {
        "complaint_id": "FP102",
        "resident_name": "Priya",
        "block": "B",
        "room_number": "202",
        "category": "Electrical",
        "issue": "Ceiling fan not working",
        "urgency": "Medium",
        "status": "Pending"
    },
    {
        "complaint_id": "FP103",
        "resident_name": "Arun",
        "block": "A",
        "room_number": "103",
        "category": "Cleaning",
        "issue": "Corridor needs cleaning",
        "urgency": "Low",
        "status": "Resolved"
    },
    {
        "complaint_id": "FP104",
        "resident_name": "Sneha",
        "block": "C",
        "room_number": "301",
        "category": "Lift",
        "issue": "Lift is not working",
        "urgency": "High",
        "status": "Pending"
    },
    {
        "complaint_id": "FP105",
        "resident_name": "Kiran",
        "block": "B",
        "room_number": "205",
        "category": "Carpentry",
        "issue": "Main door is damaged",
        "urgency": "Medium",
        "status": "In Progress"
    }
]

print("Sample complaint database loaded!")


# ============================================================
# 5. PYDANTIC MODEL FOR STRUCTURED COMPLAINT
# ============================================================

class MaintenanceComplaint(BaseModel):

    resident_name: str = Field(
        description="Name of the resident",
        min_length=2
    )

    block: str = Field(
        description="Apartment block",
        min_length=1
    )

    room_number: str = Field(
        description="Room or flat number",
        min_length=1
    )

    category: str = Field(
        description="Complaint category: Plumbing, Electrical, Cleaning, Lift, Carpentry or General"
    )

    issue_description: str = Field(
        description="Detailed description of the maintenance issue",
        min_length=3
    )

    urgency: str = Field(
        description="Urgency level: Low, Medium or High"
    )


print("Pydantic model created successfully!")


# ============================================================
# 6. STRUCTURED OUTPUT TEST
# ============================================================

structured_llm = llm.with_structured_output(MaintenanceComplaint)

sample_message = """
My name is Ravi. I live in Block A, Room 101.
There is water leakage in my bathroom.
This is urgent.
"""

try:

    structured_result = structured_llm.invoke(sample_message)

    print("\nSTRUCTURED COMPLAINT OUTPUT:")
    print(structured_result.model_dump())

except Exception as e:
    print("Structured output test error:", e)


# ============================================================
# 7. TOOL 1 - GET COMPLAINT DETAILS
# ============================================================

@tool
def get_complaint(complaint_id: str) -> str:
    """Get complete maintenance complaint details using complaint ID."""

    for complaint in complaints:

        if complaint["complaint_id"].lower() == complaint_id.lower():
            return json.dumps(complaint, indent=2)

    return "Complaint ID not found in the demo database."


# ============================================================
# 8. TOOL 2 - SEARCH COMPLAINTS
# ============================================================

@tool
def search_complaints(
    block: str = "",
    room_number: str = "",
    category: str = "",
    urgency: str = "",
    status: str = ""
) -> str:
    """
    Search maintenance complaints using block, room number,
    category, urgency or status.
    Leave a filter empty when it is not required.
    """

    matching_complaints = []

    for complaint in complaints:

        if block and block.lower() != complaint["block"].lower():
            continue

        if room_number and room_number.lower() != complaint["room_number"].lower():
            continue

        if category and category.lower() != complaint["category"].lower():
            continue

        if urgency and urgency.lower() != complaint["urgency"].lower():
            continue

        if status and status.lower() != complaint["status"].lower():
            continue

        matching_complaints.append(complaint)

    if not matching_complaints:
        return "No matching complaints found in the demo database."

    return json.dumps(matching_complaints, indent=2)


# ============================================================
# 9. TOOL 3 - LOG MAINTENANCE COMPLAINT
# ============================================================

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
    """
    Save a resident maintenance complaint to Google Sheets.
    Save only after the resident explicitly confirms the
    complete complaint details.
    """

    if not confirmed:
        return "Please get explicit confirmation from the resident before saving."

    try:

        complaint = MaintenanceComplaint(
            resident_name=resident_name,
            block=block,
            room_number=room_number,
            category=category,
            issue_description=issue_description,
            urgency=urgency
        )

        data = complaint.model_dump()

        complaint_id = "FP" + uuid.uuid4().hex[:6].upper()

        ws.append_row([
            complaint_id,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            data["resident_name"],
            data["block"],
            data["room_number"],
            data["category"],
            data["issue_description"],
            data["urgency"],
            "Pending"
        ])

        return (
            "Complaint successfully saved to Google Sheets!\n"
            f"Complaint ID: {complaint_id}\n"
            "Status: Pending"
        )

    except ValidationError as e:
        return f"Invalid complaint details: {e}"

    except Exception as e:
        return f"Unable to save complaint: {str(e)}"


print("\nAll three FixPilot tools created successfully!")


# ============================================================
# 10. CREATE FIXPILOT AI AGENT
# ============================================================

SYSTEM = """
You are FixPilot, an AI-powered Apartment Maintenance Assistant.

Your job is to help residents report and track apartment
maintenance complaints.

AVAILABLE TOOLS:

1. get_complaint:
   Retrieve complaint details using a complaint ID.

2. search_complaints:
   Search existing complaints using block, room, category,
   urgency or status.

3. log_complaint:
   Save a new maintenance complaint to Google Sheets.

RULES:

1. Be friendly and professional.
2. Understand the resident's maintenance problem.
3. Identify the correct complaint category:
   Plumbing, Electrical, Cleaning, Lift, Carpentry or General.
4. Identify urgency as Low, Medium or High.
5. Collect missing resident details by asking questions.
6. Never invent complaint IDs or complaint records.
7. Use tools to search or retrieve existing complaints.
8. Before saving a new complaint, show all collected details
   to the resident and ask for explicit confirmation.
9. Call log_complaint only after the resident explicitly
   confirms the displayed details.
10. Never claim a complaint was saved unless the tool
    successfully confirms it.
11. Do not claim that a technician has been assigned or
    an appointment has been scheduled. These features
    are not available yet.
12. If there is immediate danger, such as fire, exposed
    electrical wiring or major flooding, advise the resident
    to contact apartment management and emergency services.
13. If the resident speaks Telugu, respond in Telugu.
14. Keep answers simple and easy to understand.
"""

agent = create_agent(
    model=llm,
    tools=[
        get_complaint,
        search_complaints,
        log_complaint
    ],
    system_prompt=SYSTEM
)

print("\nFixPilot AI Agent created successfully!")


# ============================================================
# 11. CHAT HISTORY
# ============================================================

history = []


# ============================================================
# 12. CHATBOT INTERFACE
# ============================================================

print("\n" + "=" * 55)
print("          FIXPILOT MAINTENANCE AI AGENT")
print("=" * 55)

print("Report complaints, search existing complaints or")
print("check complaint details.")
print("Type 'exit' to stop the chatbot.")

while True:

    user_input = input("\nYou: ").strip()

    if user_input.lower() in ["exit", "quit", "stop"]:
        print("\nThank you for using FixPilot!")
        break

    if not user_input:
        continue

    try:

        response = agent.invoke({
            "messages": history + [
                HumanMessage(content=user_input)
            ]
        })

        history = response["messages"]

        final_message = history[-1].content

        if isinstance(final_message, list):
            final_message = json.dumps(
                final_message,
                ensure_ascii=False
            )

        print("\nFixPilot:", final_message)

        print("\n--- AGENT TRACE ---")
        history[-1].pretty_print()

    except Exception as e:

        print("\nSorry! Something went wrong.")
        print("Error:", str(e))
        print("Please try again.")


# ============================================================
# END OF DAY 4 PROJECT
# ============================================================
