# Day 5 – Memory and RAG: FixPilot AI Agent

## Purpose

This project applies the Day 5 Memory and RAG task to the FixPilot – Apartment Maintenance AI Agent.

The original RAG workflow extracts information, creates embeddings, retrieves relevant content, and uses a Groq model to answer questions. The customized version uses ChromaDB to store apartment maintenance knowledge and adds an AI agent with conversation memory.

## What Is Implemented

### 1. Knowledge in ChromaDB

Approximately 20 separate maintenance facts about FixPilot are stored as individual documents in a ChromaDB collection.

These facts cover:

- Apartment maintenance categories.
- Plumbing, electrical, cleaning, lift and carpentry issues.
- Complaint registration procedures.
- Resident information, including name, block and room number.
- Complaint urgency levels: Low, Medium and High.
- Complaint statuses: Pending, In Progress and Resolved.
- Complaint ID lookup.
- Technician assignment and appointment scheduling policies.
- Resident confirmation before complaint registration.
- Emergency maintenance procedures.

Each fact is stored as an individual document so the system can retrieve relevant information for different questions.

### 2. Search Tool

The `search_maintenance(question)` tool searches the ChromaDB collection for facts related to the user's question.

Its docstring lists the topics covered by the FixPilot knowledge base. The search tool uses Sentence Transformers embeddings to find relevant information based on meaning rather than relying only on exact keyword matches.

When a question is unrelated to the project or the required information cannot be found with sufficient similarity, the search tool returns `NO_MATCH` rather than treating unrelated information as a fact.

For example, when a resident asks, "What are the different maintenance complaint categories?", the search tool retrieves the relevant maintenance category information.

### 3. Agent and Checkpointer

The search tool is connected to an agent using Groq's `openai/gpt-oss-20b` model.

The agent uses `InMemorySaver` as a checkpointer to maintain conversation history. Each conversation is identified by a `thread_id`.

Two different thread IDs, `resident-ravi` and `resident-priya`, are used to test whether separate conversations maintain their own histories.

Using the same thread ID continues an existing conversation, while using a different thread ID creates a separate conversation.

### 4. Handling Unknown Questions

The chatbot is instructed to answer using information retrieved from the FixPilot maintenance knowledge base.

If the search tool returns `NO_MATCH`, it should respond:

"That information is not available in the FixPilot maintenance knowledge base."

For example, the knowledge base does not specify:

- The apartment owner's name.
- The total number of apartments.
- Actual technician phone numbers.
- Tomorrow
