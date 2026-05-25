from graph.graph_retriever import retrieve_graph_context
from llm.azure_openai_client import AzureLLM

llm = AzureLLM()


def ask_graph_rag(question):

    graph_context = retrieve_graph_context(question)

    prompt = f"""
    You are a hospital AI assistant.

    Hospital database:
    {graph_context}

    User question:
    {question}

    Give answer only from hospital database.
    """

    response = llm.generate(prompt)

    return response