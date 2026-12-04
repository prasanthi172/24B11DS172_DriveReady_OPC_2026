# Day 4 – FixPilot AI Apartment Maintenance Agent

## Project Overview

FixPilot is an AI-powered apartment maintenance agent developed as part of the AI Agents Workshop – Day 4.

The agent helps apartment residents report maintenance issues, identify the appropriate maintenance category, search existing complaints, and submit maintenance enquiries through a conversational interface. It uses AI tools to perform specific tasks and structured output to collect resident complaint details accurately.

## Technologies Used

- Python
- LangChain
- LangChain-Groq
- Groq LLM
- Pydantic
- Google Colab
- Google Sheets
- gspread

## Features

### 1. Maintenance Issue Identification

- Identifies maintenance problems reported by residents.
- Classifies complaints into appropriate categories.
- Provides helpful responses based on the reported issue.
- Handles missing complaint information through follow-up questions.

### 2. Complaint Search

- Searches existing complaints based on resident requirements.
- Filters complaints using:
  - Maintenance category
  - Block number
  - Room number
  - Complaint urgency
  - Complaint status

### 3. Structured Complaint Collection

Uses a Pydantic model named `MaintenanceComplaint` to validate resident complaint information:

- Resident name
- Block number
- Room number
- Maintenance category
- Issue description
- Urgency level
- Additional complaint details

### 4. Google Sheets Integration

- Saves confirmed resident complaints to Google Sheets.
- Stores complaint information in a structured format.
- Validates complaint details before saving.
- Avoids saving incomplete or unconfirmed complaints.

### 5. AI Agent with Tools

The FixPilot agent uses three tools:

- `get_complaint`
- `search_complaints`
- `log_complaint`

The agent collects missing complaint details, identifies the appropriate maintenance category, and asks the resident for confirmation before saving a complaint to Google Sheets.

## Sample Maintenance Complaint Catalogue

| Complaint ID | Category | Block | Room | Issue | Urgency |
|---|---|---|---|---|---|
| 1 | Plumbing | A | 101 | Bathroom water leakage | High |
| 2 | Electrical | B | 202 | Bedroom fan not working | Medium |
| 3 | Cleaning | A | 103 | Corridor cleaning required | Low |
| 4 | Lift | C | 301 | Lift not working | High |
| 5 | Carpentry | B | 205 | Bedroom door damaged | Medium |

*Note: These are sample demonstration complaints used for testing the AI agent. They are not verified live maintenance records.*

## Day 4 Tasks Completed

- Converted maintenance-related Python functions into LangChain tools using `@tool`.
- Created a Pydantic model for structured maintenance complaint information.
- Tested structured output using resident complaint messages.
- Integrated Google Sheets with the agent using a `log_complaint` tool.
- Implemented complaint searching based on category, block, room and urgency.
- Added resident confirmation before saving complaints.
- Inspected agent execution and tool traces using `pretty_print()`.

## Sample Test Scenarios

1. Reporting a bathroom water leakage issue.
2. Checking the details of Complaint ID 1.
3. Searching for electrical complaints.
4. Finding high-priority maintenance complaints.
5. Searching complaints in Block A.
6. Submitting an incomplete maintenance complaint.
7. Testing invalid complaint details.
8. Confirming a complaint before saving it to Google Sheets.

## Project Files

- `AI_Agent.ipynb` – Main Colab notebook containing the implementation.
- `business_facts.txt` – FixPilot maintenance policies, complaint categories, apartment information and FAQs for the next RAG tutorial.
- `tests.csv` – Test scenarios and expected agent behaviour.
- `README.md` – Project documentation.

## How to Run

1. Open the notebook in Google Colab.
2. Install the required Python packages.
3. Add your `GROQ_API_KEY` to Colab Secrets.
4. Authenticate your Google account when prompted.
5. Run the notebook cells in order.
6. Interact with the FixPilot AI assistant.

## Security

- API keys and credentials must be stored securely.
- Do not upload API keys, passwords or private credentials to GitHub.
- Keep Google Sheets sharing permissions restricted.
- Save resident complaints only after obtaining resident confirmation.
- Protect resident contact information and apartment details.

## Learning Outcome

This project demonstrates how AI agents can use tools, validate structured data, handle apartment maintenance requests, and connect with external services
