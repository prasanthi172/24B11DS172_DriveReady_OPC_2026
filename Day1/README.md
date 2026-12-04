# Day 1: First LLM Chatbot (FixPilot – Apartment Maintenance Assistant)

## Goal

Build the first AI chatbot for FixPilot using an LLM through LangChain and Groq. Give it a system prompt so it understands apartment maintenance complaints and provides relevant assistance within a defined task.

## What this notebook does

1. Installs and imports `langchain_groq`.
2. Reads the Groq API key from Colab Secrets (`GROQ_API_KEY`) and creates the model: `ChatGroq(model="openai/gpt-oss-120b", temperature=0)`.
3. Defines a system prompt for the FixPilot Apartment Maintenance Assistant:
   - **Purpose:** Helps apartment residents report and understand maintenance issues.
   - **Categories:** Identifies plumbing, electrical, cleaning, lift, carpentry, and general maintenance issues.
   - **Requirements:** Collects the resident's block, room number, issue description, and urgency.
   - **Rules:** Never invent employee details, appointment times, repair status, or availability. Do not claim that a technician has been assigned or an appointment has been booked without actual confirmation.
   - **Format:** Provides polite, simple, and helpful replies in under 60 words.
4. Wraps the model call in an `ask(question)` function that sends a `system` message and a `human` message.
5. Tests the chatbot with the question: "There is a water leakage problem in my bathroom. Can you help me?"
6. Introduces prompt injection awareness to identify suspicious instructions that attempt to override the chatbot's original rules.

## Key ideas

- **Message roles:** `system` (instructions), `human` (resident's message), `ai` (model's reply).
- **System prompt:** Keeps the chatbot focused on apartment maintenance assistance.
- **LLM integration:** Connects FixPilot to Groq through LangChain.
- **Prompt injection:** Understands attempts to manipulate the chatbot into ignoring its instructions.
- **Complaint understanding:** Identifies maintenance categories and collects necessary information.
- **AI agent foundation:** Establishes the first step toward an intelligent maintenance agent.

## How to run

1. Get a free API key at https://console.groq.com/keys
2. Open Google Colab.
3. Open **Secrets** (key icon), add `GROQ_API_KEY`, and enable **Notebook access**.
4. Install the required packages.
5. Run the notebook cells in order.
6. Test the chatbot with different apartment maintenance complaints.

## Files

- `Day01.ipynb` – First LLM chatbot for FixPilot.
- `README.md` – Project overview and instructions.

## Expected Output

A working AI-powered apartment maintenance chatbot that understands residents' complaints, identifies the maintenance category, asks relevant follow-up questions, and guides residents through the complaint registration process.

## Future Enhancements

- Add a Complaint Classification Agent.
- Add an Employee Assignment Agent.
- Connect a MongoDB apartment maintenance database.
- Add an Employee Availability Checking Agent.
- Add an Appointment Scheduling Agent.
- Add a Resident Notification Agent.
- Build a MERN stack web interface.
- Develop a complete autonomous apartment maintenance workflow with resident approval for appointment bookings.
