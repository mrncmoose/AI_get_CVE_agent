from langchain_community.llms import Ollama

from langchain.agents import create_tool_calling_agent
from langchain.agents.agent import AgentExecutor

from langchain_core.prompts import PromptTemplate
from langchain_core.tools import Tool
import requests

# 1. Define a tool to search for CVEs
def search_cve(query: str) -> str:
    """Searches for CVE information using a public API.
    The query can be a CVE ID (e.g., CVE-2023-1234) or a keyword.
    """
    try:
        # Example using NVD API (National Vulnerability Database)
        # You might need to adjust the API endpoint or use other sources
        url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={query}"
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for HTTP errors
        data = response.json()

        if data and data.get("vulnerabilities"):
            # Extract relevant information from the first vulnerability found
            vulnerability = data["vulnerabilities"][0]["cve"]
            cve_id = vulnerability.get("id", "N/A")
            description = vulnerability["descriptions"][0]["value"] if vulnerability.get("descriptions") else "No description available."
            return f"CVE ID: {cve_id}\nDescription: {description}"
        else:
            return f"No CVE information found for '{query}'."
    except requests.exceptions.RequestException as e:
        return f"Error connecting to CVE API: {e}"
    except Exception as e:
        return f"An unexpected error occurred: {e}"

tools = [
    Tool(
        name="CVE_Search",
        func=search_cve,
        description="Useful for looking up Common Vulnerabilities and Exposures (CVE) information. Input should be a CVE ID (e.g., CVE-2023-1234) or a keyword related to a vulnerability."
    )
]

# 2. Initialize Ollama LLM
llm = Ollama(model="llama2")  # Replace "llama2" with your desired Ollama model

# 3. Create the agent prompt
prompt_template = PromptTemplate.from_template("""
Answer the following questions as best you can. You have access to the following tools:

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
Thought: {agent_scratchpad}
""")

# 4. Create the agent
agent = create_react_agent(llm, tools, prompt_template)

# 5. Create the agent executor
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)

# 6. Example usage
if __name__ == "__main__":
    while True:
        user_query = input("Enter a CVE ID or search query (or 'exit' to quit): ")
        if user_query.lower() == 'exit':
            break
        result = agent_executor.invoke({"input": user_query})
        print(result["output"])