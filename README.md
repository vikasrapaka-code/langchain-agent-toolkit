# 🧰 LangChain Agent Toolkit

A small ReAct-style LangChain agent equipped with custom tools. Ask it a
question and it decides for itself which tool(s) to call — a calculator, a
Wikipedia lookup, and a unit converter — reasoning step by step until it has
a final answer.

## Example

```
> What is 15% of 240, and how many kilometers is that in miles?

Thought: I need to calculate 15% of 240 first, then convert to miles.
Action: calculator
Action Input: 240 * 0.15
Observation: 36.0
Thought: Now convert 36 km to miles.
Action: unit_converter
Action Input: 36 km to mi
Observation: 22.3694 mi
Thought: I now know the final answer.
Final Answer: 15% of 240 is 36, which is about 22.37 miles.
```

## Tools included

| Tool | Description |
|---|---|
| `calculator` | Safely evaluates arithmetic expressions (`+ - * / **`) without using `eval()` — parses to an AST and only allows numeric operations. |
| `wikipedia_summary` | Fetches a short factual summary of a topic from the Wikipedia REST API. |
| `unit_converter` | Converts values between km↔mi, kg↔lb, and °C↔°F. |

## Tech stack

- Python
- [LangChain](https://www.langchain.com/) (`create_react_agent`, `AgentExecutor`)
- OpenAI chat models
- `requests` for the Wikipedia API call

## Getting started

```bash
git clone https://github.com/vikasrapaka-code/langchain-agent-toolkit.git
cd langchain-agent-toolkit
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env and add your OPENAI_API_KEY

python agent.py "What is 15% of 240, and how many kilometers is that in miles?"
# or run with no arguments for an interactive prompt
python agent.py
```

## Running the tests

The tool logic itself (calculator parsing, unit conversion) is tested without
requiring an OpenAI API key:

```bash
pip install pytest
pytest test_tools.py
```

## Project structure

```
langchain-agent-toolkit/
├── agent.py          # Agent setup + CLI entry point
├── tools.py           # Custom LangChain tools
├── test_tools.py       # Unit tests for tool logic
├── requirements.txt
├── .env.example
└── README.md
```

## Possible extensions

- Add more tools (web search, code execution sandbox, file I/O)
- Add conversation memory across turns
- Wrap the agent in a small Streamlit or FastAPI front-end
