
# ============================================================
# DAY 5 - FIXPILOT AI AGENT
# MEMORY + RAG USING CHROMADB, LANGCHAIN AND GROQ
# ============================================================

!pip install -q -U langchain langchain-groq langgraph chromadb sentence-transformers

# ============================================================
# 1. IMPORT LIBRARIES
# ============================================================

import os
import chromadb

from google.colab import userdata
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction


# ============================================================
# 2. GROQ CONNECTION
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
# 3. FIXPILOT MAINTENANCE KNOWLEDGE BASE
# 20 FACTS - ONE FACT PER DOCUMENT
# ============================================================

maintenance_facts = [

    "FixPilot is a demonstration AI assistant for apartment maintenance management.",

    "Residents can report maintenance complaints through FixPilot.",

    "FixPilot supports plumbing, electrical, cleaning, lift, carpentry and general maintenance categories.",

    "Residents should provide their name, phone number, email, block number and room number when registering.",

    "A maintenance complaint should include a clear description of the problem.",

    "Plumbing complaints include water leakage, blocked drains and tap problems.",

    "Electrical complaints include faulty fans, lights, switches and power problems.",

    "Cleaning complaints include dirty corridors, garbage and unclean common areas.",

    "Lift complaints include lift breakdowns and lift door problems.",

    "Carpentry complaints include damaged doors, windows and furniture.",

    "FixPilot classifies maintenance complaints into suitable categories.",

    "Maintenance urgency levels are Low, Medium and High.",

    "High urgency complaints should be given priority over low urgency complaints.",

    "Complaint statuses can be Pending, In Progress or Resolved.",

    "Residents should receive a complaint ID after successful complaint registration.",

    "Residents should confirm their complaint details before the complaint is submitted.",

    "A suitable technician should be selected according to the maintenance complaint category.",

    "Technician appointment suggestions should depend on actual technician availability.",

    "Residents should approve a proposed appointment before a technician visit is confirmed.",

    "In an emergency involving immediate danger, residents should contact apartment management or emergency services.",

    "The FixPilot demonstration knowledge base does not contain live technician contact details.",

    "The FixPilot demonstration knowledge base does not contain real-time technician availability.",

    "The FixPilot demonstration knowledge base does not contain actual apartment employee schedules.",

    "Residents can ask questions about complaint categories, registration, urgency and complaint status.",

    "FixPilot should not invent complaint records, technician details or appointment availability."

]

fact_ids = [
    f"fact_{i:03d}"
    for i in range(1, len(maintenance_facts) + 1)
]

print("Number of maintenance facts:", len(maintenance_facts))


# ============================================================
# 4. CREATE CHROMADB COLLECTION
# ============================================================

# Sentence Transformers converts text into numerical embeddings.

embedding_function = SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# In-memory ChromaDB database.

chroma_client = chromadb.Client()

collection = chroma_client.get_or_create_collection(
    name="fixpilot_maintenance_knowledge",
    embedding_function=embedding_function,
    metadata={"hnsw:space": "cosine"}
)

# Avoid duplicate IDs when rerunning this cell.

existing_ids = set(collection.get()["ids"])

new_facts = [
    (fact_id, fact)
    for fact_id, fact in zip(fact_ids, maintenance_facts)
    if fact_id not in existing_ids
]

if new_facts:
    collection.add(
        ids=[item[0] for item in new_facts],
        documents=[item[1] for item in new_facts]
    )

print("ChromaDB collection created successfully!")
print("Total stored facts:", collection.count())


# ============================================================
# 5. MAINTENANCE KNOWLEDGE SEARCH FUNCTION
# ============================================================

def search_maintenance_knowledge(question, number_of_results=5):
    """
    Search FixPilot maintenance knowledge using semantic similarity.

    Topics covered:
    complaint registration, maintenance categories, urgency,
    complaint status, technician assignment policies,
    appointment confirmation and emergency procedures.

    Returns NO_MATCH if relevant information is unavailable.
    """

    total_documents = collection.count()

    if total_documents == 0:
        return "NO_MATCH"

    results = collection.query(
        query_texts=[question],
        n_results=min(number_of_results, total_documents)
    )

    documents = results["documents"][0]
    distances = results["distances"][0]

    if not documents:
        return "NO_MATCH"

    # Cosine distance: lower means more similar.

    best_distance = distances[0]

    # Adjust this threshold after testing.

    if best_distance > 0.65:
        return "NO_MATCH"

    output = "Relevant FixPilot maintenance facts:\n"

    for document, distance in zip(documents, distances):

        if distance <= 0.75:

            output += (
                f"\n- {document}"
                f"\n  Similarity distance: {distance:.3f}\n"
            )

    if output == "Relevant FixPilot maintenance facts:\n":
        return "NO_MATCH"

    return output


# ============================================================
# 6. TEST CHROMADB SEARCH
# ============================================================

test_question = "What are the different maintenance complaint categories?"

print("\nSEARCH QUESTION:")
print(test_question)

print("\nRETRIEVED KNOWLEDGE:")
print(search_maintenance_knowledge(test_question))


# ============================================================
# 7. CREATE LANGCHAIN SEARCH TOOL
# ============================================================

@tool
def search_maintenance(question: str) -> str:
    """
    Search the FixPilot maintenance knowledge base.

    Topics include complaint registration, maintenance categories,
    urgency levels, complaint statuses, technician policies,
    appointment confirmation and emergency procedures.

    Returns NO_MATCH when the information is unavailable.
    """

    return search_maintenance_knowledge(question)


print("\nFixPilot RAG search tool created successfully!")


# ============================================================
# 8. CREATE AGENT WITH CONVERSATION MEMORY
# ============================================================

# InMemorySaver stores conversation checkpoints in memory.

checkpointer = InMemorySaver()

SYSTEM_PROMPT = """
You are FixPilot, an AI-powered apartment maintenance assistant.

You help apartment residents understand maintenance procedures
and get information from the FixPilot knowledge base.

IMPORTANT RULES:

1. Use the search_maintenance tool to answer questions about
   FixPilot maintenance knowledge.

2. Answer using only facts returned by the search tool.

3. If the tool returns NO_MATCH, say exactly:

   "That information is not available in the FixPilot maintenance knowledge base."

4. Never invent maintenance policies, technician details,
   complaint records or appointment availability.

5. FixPilot is a demonstration project.
   Do not claim that you have access to live employee schedules
   or real-time technician availability.

6. Use conversation memory to understand follow-up questions.

7. Keep each resident's conversation separate using thread IDs.

8. Be friendly and provide simple answers.

9. If the resident speaks Telugu, respond in Telugu.

10. Remember resident details shared in the current conversation
    when answering follow-up questions.

11. Do not claim that a complaint has been registered,
    a technician assigned or an appointment booked unless
    an actual tool confirms that action.

12. If a resident reports immediate danger, advise them to
    contact apartment management or emergency services.
"""

agent = create_agent(
    model=llm,
    tools=[search_maintenance],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=checkpointer
)

print("FixPilot RAG agent created successfully!")


# ============================================================
# 9. TEST TWO DIFFERENT RESIDENT THREADS
# ============================================================

print("\n========== RESIDENT 1: RAVI ==========")

config_ravi = {
    "configurable": {
        "thread_id": "resident-ravi"
    }
}

response1 = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "My name is Ravi. I live in Block A, Room 101. I have a plumbing problem."
            }
        ]
    },
    config=config_ravi
)

print(response1["messages"][-1].content)


print("\n========== RESIDENT 2: PRIYA ==========")

config_priya = {
    "configurable": {
        "thread_id": "resident-priya"
    }
}

response2 = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "My name is Priya. I live in Block B, Room 202. I have an electrical problem."
            }
        ]
    },
    config=config_priya
)

print(response2["messages"][-1].content)


# ============================================================
# 10. TEST MEMORY - CONTINUE RAVI'S CONVERSATION
# ============================================================

print("\n========== RAVI'S FOLLOW-UP ==========")

response3 = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "What is my name, block number and room number?"
            }
        ]
    },
    config=config_ravi
)

print(response3["messages"][-1].content)


# ============================================================
# 11. TEST UNKNOWN QUESTIONS
# ============================================================

unknown_questions = [

    "What is the name of the apartment owner?",

    "What is the phone number of the plumbing technician?",

    "How many employees work in this apartment?",

    "Which technician is available tomorrow at 10 AM?"

]

print("\n========== UNKNOWN QUESTION TESTS ==========")

for question in unknown_questions:

    print("\nQuestion:", question)

    result = search_maintenance_knowledge(question)

    print("Search result:", result)


# ============================================================
# 12. RETRIEVAL TESTS - 11 CHECKS
# ============================================================

retrieval_tests = [

    {
        "question": "Which maintenance categories does FixPilot support?",
        "expected": "plumbing"
    },

    {
        "question": "What information should residents provide during registration?",
        "expected": "phone number"
    },

    {
        "question": "What are examples of plumbing complaints?",
        "expected": "water leakage"
    },

    {
        "question": "What are examples of electrical complaints?",
        "expected": "fans"
    },

    {
        "question": "What are the different urgency levels?",
        "expected": "High"
    },

    {
        "question": "What are the possible complaint statuses?",
        "expected": "Pending"
    },

    {
        "question": "What should a resident receive after complaint registration?",
        "expected": "complaint ID"
    },

    {
        "question": "When should a complaint be submitted?",
        "expected": "confirms"
    },

    {
        "question": "How should a technician be selected?",
        "expected": "complaint category"
    },

    {
        "question": "When should an appointment be confirmed?",
        "expected": "approve"
    },

    {
        "question": "What should residents do in an emergency?",
        "expected": "emergency services"
    }

]

passed = 0
failed = 0

print("\n========== RETRIEVAL TEST RESULTS ==========")

for index, test in enumerate(retrieval_tests, start=1):

    result = search_maintenance_knowledge(
        test["question"],
        number_of_results=5
    )

    # Check whether the expected information appears
    # in the retrieved documents.

    matched = (
        result != "NO_MATCH"
        and test["expected"].lower() in result.lower()
    )

    if matched:

        print(f"Test {index}: PASS")
        passed += 1

    else:

        print(f"Test {index}: FAIL")
        print("Question:", test["question"])
        print("Expected:", test["expected"])
        print("Retrieved:", result)

        failed += 1


total = len(retrieval_tests)

pass_rate = (passed / total) * 100

print("\n========== FINAL TEST SUMMARY ==========")

print("Total tests:", total)
print("Passed:", passed)
print("Failed:", failed)

print(f"Actual pass rate: {pass_rate:.2f}%")

if pass_rate >= 80:

    print("Target achieved: At least 80%")

else:

    print("Target not achieved. Review retrieval results and threshold.")


# ============================================================
# 13. INTERACTIVE FIXPILOT CHATBOT
# ============================================================

print("\n" + "=" * 55)

print("       FIXPILOT - DAY 5 RAG CHATBOT")

print("=" * 55)

print("Enter a resident thread ID to start or continue a chat.")

print("Use the same ID to continue that resident's conversation.")

print("Type 'exit' to stop.")


thread_id = input("\nResident thread ID: ").strip()

if not thread_id:
    thread_id = "resident-demo"


chat_config = {
    "configurable": {
        "thread_id": thread_id
    }
}


while True:

    user_input = input("\nYou: ").strip()

    if user_input.lower() in ["exit", "quit", "stop"]:

        print("\nThank you for using FixPilot!")

        break

    if not user_input:
        continue

    try:

        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": user_input
                    }
                ]
            },
            config=chat_config
        )

        print("\nFixPilot AI Assistant:")

        print(response["messages"][-1].content)

    except Exception as error:

        print("\nSomething went wrong:", error)

        print("Please try again.")


# ============================================================
# END OF DAY 5 - FIXPILOT AI AGENT
# ============================================================
