"""
LangChain Agent Toolkit — CLI demo
-----------------------------------
A small ReAct-style LangChain agent equipped with custom tools (calculator,
Wikipedia lookup, unit converter). The agent decides which tool(s) to call
based on the user's question, then combines the results into a final answer.

Run:
    python agent.py "What is 15% of 240, and how many kilometers is that in miles?"
    python agent.py                # drops into an interactive prompt
"""

import os
import sys

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain import hub

from tools import ALL_TOOLS

load_dotenv()

REACT_PROMPT_FALLBACK = """Answer the following questions as best you can. You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought:{agent_scratchpad}"""


def build_agent_executor() -> AgentExecutor:
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and add your "
            "OpenAI API key before running the agent."
        )

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    try:
        prompt = hub.pull("hwchase17/react")
    except Exception:
        # Offline fallback if langchain hub is unreachable.
        from langchain_core.prompts import PromptTemplate

        prompt = PromptTemplate.from_template(REACT_PROMPT_FALLBACK)

    agent = create_react_agent(llm, ALL_TOOLS, prompt)
    return AgentExecutor(
        agent=agent,
        tools=ALL_TOOLS,
        verbose=True,
        handle_parsing_errors=True,
    )


def main():
    executor = build_agent_executor()

    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        result = executor.invoke({"input": question})
        print("\nFinal Answer:", result["output"])
        return

    print("LangChain Agent Toolkit — type a question, or 'exit' to quit.")
    while True:
        question = input("\n> ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        result = executor.invoke({"input": question})
        print("\nFinal Answer:", result["output"])


if __name__ == "__main__":
    main()
