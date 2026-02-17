from phi.agent.agent import Agent
from phi.model.groq.groq import Groq
from phi.tools.googlesearch import GoogleSearch
from dotenv import load_dotenv
import datetime
import time
from fastapi import FastAPI
load_dotenv()



app = FastAPI()

now = datetime.datetime.now()

# Define the new prompt
@app.post("/main")
def chat_loop(question):
    print("🧠 CS-only Agent (type 'exit' to quit)\n")

    
    user_input = question.strip()

    if user_input.lower() in {"exit", "quit"}:
        print("Goodbye.")


    # Hard CS gate
    if not is_cs_topic(user_input):
        return "Agent> Sorry, I do not handle topics outside Computer Science. I am CS-only.\n"

    # Build prompt dynamically
    now = datetime.datetime.now()
    title = f"CS_Response_{now.strftime('%Y-%m-%d_%H-%M')}"

    prompt = f"""
You are a **Computer Science–only expert agent**.

RULES:
- You ONLY answer Computer Science topics.
- You may use web search tools ONLY for CS verification.
- If the topic is not CS, refuse immediately.

User Question:
\"\"\"{user_input}\"\"\"

Your job:
1. Understand the question.
2. Answer clearly and precisely.
3. Verify important claims using the internet if needed.
4. Respond using Markdown with the following sections:
- Your Thoughts
- Direct Answer
- Verified Facts
- Learning Resources
- Summary
- Recommendations
- Date and Title
"""

    try:
        response = safe_agent_run(prompt)
        return response.content
    except Exception as e:
        return f"Agent error: {e}\n"

# Build the agent
agent = Agent(
    model=Groq(id="llama-3.3-70b-versatile"),
    tools=[
        
        GoogleSearch()

        ],
        instructions=[
        "You are a Computer Science ONLY agent.",
        "Refuse any topic outside Computer Science.",
        "If the topic is not CS, reply with: "
        "'Sorry, I do not handle topics outside Computer Science. I am CS-only.'",
        "Never use tools for non-CS topics."    ],
    show_tool_calls=True,
    markdown=True,
)


# enforce only CS topics
CS_KEYWORDS = [
    "programming", "python", "go", "rust", "javascript", "typescript",
    "computer science", "algorithm", "data structure", "ai", "machine learning",
    "deep learning", "neural network", "linux", "kernel", "os",
    "network", "tcp", "ip", "http", "database", "sql", "nosql",
    "security", "cryptography", "blockchain", "compiler", "interpreter",
    "cloud", "docker", "kubernetes", "backend", "frontend", "api"
]

def is_cs_topic(text: str) -> bool:
    text = text.lower()
    return any(keyword in text for keyword in CS_KEYWORDS)



# Delay to prevent rate limiting
def safe_agent_run(prompt, retries=3, delay=2):
    for i in range(retries):
        try:
            response = agent.run(prompt)
            return response
        except Exception as e:
            print(f"Attempt {i+1} failed: {e}")
            time.sleep(delay * (2 ** i))  # Exponential backoff
    raise RuntimeError("All retries failed.")





