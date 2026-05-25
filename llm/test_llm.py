from llm.azure_openai_client import AzureLLM

llm = AzureLLM()

response = llm.generate(
    "Say hello in one sentence"
)

print(response)