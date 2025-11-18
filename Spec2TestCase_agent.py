from langchain_community.llms import Ollama
from langchain_core.prompts import ChatPromptTemplate

# 1. Load the requirements document
with open("requirements.txt", "r") as f:
    requirements_content = f.read()

# 2. Initialize Ollama LLM
llm = Ollama(model="llama3")

# 3. Define a Prompt Template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an AI assistant specialized in software testing. Your task is to generate comprehensive test cases based on the provided software requirements. Each test case should include a Title, Preconditions, Steps, Expected Result, and Priority."),
    ("user", "Generate test cases for the following requirements document:\n\n{requirements_document}")
])

# 4. Create a Chain
chain = prompt | llm

# 5. Invoke the Agent
generated_test_cases = chain.invoke({"requirements_document": requirements_content})

# 6. (Optional) Parse and save the test cases
# This part would involve parsing 'generated_test_cases' and saving it in a desired format.
print(generated_test_cases)
