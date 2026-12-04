# Day 6 – FixPilot LangGraph Router

## Overview

This project is part of the **AI Agents Workshop – Day 6: Workflows, Planning and LangGraph**.

It demonstrates how to build an AI-powered apartment maintenance support system for **FixPilot** using LangGraph and LangChain.

The system receives resident messages, identifies their intent, and routes them to the appropriate specialized agent.

It supports maintenance-related questions, complaint searches, and new maintenance complaint registration.

## Project Name

`Day6_FixPilot_LangGraph_Router`

## Objectives

- Understand workflows and multi-agent systems.
- Learn how to build a router using LangGraph.
- Classify resident messages using an LLM.
- Create specialized FAQ and Complaint agents.
- Integrate tools with AI agents.
- Store and retrieve maintenance FAQ information using ChromaDB.
- Manage maintenance complaints using Python.
- Understand conditional routing using LangGraph.
- Use conversation memory to maintain separate resident conversations.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming language |
| LangChain | Building AI agents and tools |
| LangGraph | Workflow orchestration and routing |
| Groq | LLM inference |
| ChromaDB | Vector database for FAQ retrieval |
| Sentence Transformers | Convert FAQ text into embeddings |
| Pydantic | Structured output validation |
| Google Colab | Development environment |

## System Architecture

The project follows a router-based workflow architecture.

**Resident Message → Intent Classifier → Conditional Router**

Based on the identified intent, the message is sent to one of three paths:

1. **FAQ Agent:** Handles questions about maintenance categories, complaint registration, urgency levels, complaint statuses, maintenance procedures and existing complaint details.
2. **Complaint Agent:** Collects resident details, understands maintenance issues, searches existing complaints and saves new complaints after resident confirmation.
3. **Other Response:** Handles greetings and unrelated questions with a fixed response.

Each path ends after generating its response.

## Agents and Tools

### 1. FAQ Agent

Answers resident questions using the following tools:

- `search_faq()` – Retrieves relevant maintenance information from ChromaDB.
- `get_complaint()` – Retrieves complaint details using a complaint ID.
- `search_complaints()` – Searches complaints based on block, room number, category, urgency and status.

### 2. Complaint Agent

Handles resident maintenance complaints using:

- `get_complaint()` – Checks an existing complaint.
- `search_complaints()` – Searches existing maintenance complaints.
- `log_complaint()` – Saves a new complaint after resident confirmation.

The complaint collects:

- Resident name
