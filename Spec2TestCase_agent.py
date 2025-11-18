from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
import pandas as pd
from docx import Document
import argparse


def parse_word_document(file_path):
    """
    Reads a Word document and extracts its text content.

    Args:
        file_path (str): The path to the Word document (.docx).

    Returns:
        str: The extracted text content of the document,
             or None if an error occurs.
    """
    try:
        document = Document(file_path)
        full_text = []
        for paragraph in document.paragraphs:
            full_text.append(paragraph.text)
        return "\n".join(full_text)
    except Exception as e:
        print(f"Error reading or parsing document: {e}")
        return None

# Example usage:
# document_text = parse_word_document("path/to/your/document.docx")
# if document_text:
#     print("Document content extracted successfully.")
#     # Now 'document_text' can be used as input for an AI agent
# else:
#     print("Failed to extract document content.")

def read_and_parse_excel(file_path: str, sheet_name: str = 0, header: int = 0) -> pd.DataFrame:
    """
    Reads and parses an Excel file into a pandas DataFrame.

    Args:
        file_path (str): The path to the Excel file (.xlsx or .xls).
        sheet_name (str or int, optional): The name or index of the sheet to read.
                                          Defaults to 0 (the first sheet).
        header (int, optional): The row number to use as the column names (0-indexed).
                                Defaults to 0 (the first row).

    Returns:
        pd.DataFrame: A pandas DataFrame containing the parsed data from the Excel sheet.
                      Returns an empty DataFrame if an error occurs during reading.
    """
    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name, header=header)
        # Optional: Perform basic data cleaning or preprocessing steps here
        # Example: Drop rows with all NaN values
        df = df.dropna(how='all')
        # Example: Convert column names to lowercase and replace spaces with underscores
        df.columns = [str(col).strip().lower().replace(" ", "_") for col in df.columns]
        return df
    except FileNotFoundError as noFileError:
        print(f"Error: The file '{file_path}' was not found.")
        raise noFileError
    except Exception as e:
        print(f"An error occurred while reading the Excel file: {e}")
        raise e

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Generate test cases from an integration requirements document in word.")
    parser.add_argument("--requirements_file", type=str,
                        help="Path to the requirements document file.")
    args = parser.parse_args()
    requirements_file = None
    if args.requirements_file:
        requirements_file = args.requirements_file
        # data_for_agent = read_and_parse_excel(requirements_file, sheet_name=args.sheet_name)
        # if not data_for_agent.empty:
        #     print("Successfully read and parsed Excel data.")

        # agent_input_format = data_for_agent.to_dict(orient='records')
        agent_input_format = parse_word_document(requirements_file)
        llm = OllamaLLM(model="llama3")
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an AI assistant specialized in software testing. Your task is to generate comprehensive test cases based on the provided software requirements. Each test case should include a Title, Preconditions, Steps, Expected Result, and Priority."),
            ("user", "Generate test cases for the following requirements document:\n\n{agent_input_format}")
        ])
        chain = prompt | llm
        generated_test_cases = chain.invoke({"requirements_document": agent_input_format})

        print(generated_test_cases)
        
# 2. Initialize Ollama LLM
# llm = OllamaLLM(model="llama2")
# try:  magistral?  Doesn't work with GPU on linux laptop


# 3. Define a Prompt Template
# prompt = ChatPromptTemplate.from_messages([
#     ("system", "You are an AI assistant specialized in software testing. Your task is to generate comprehensive test cases based on the provided software requirements. Each test case should include a Title, Preconditions, Steps, Expected Result, and Priority."),
#     ("user", "Generate test cases for the following requirements document:\n\n{requirements_document}")
# ])

# 4. Create a Chain
# chain = prompt | llm

# 5. Invoke the Agent
# generated_test_cases = chain.invoke({"requirements_document": requirements_content})

# 6. (Optional) Parse and save the test cases
# This part would involve parsing 'generated_test_cases' and saving it in a desired format.
# print(generated_test_cases)
