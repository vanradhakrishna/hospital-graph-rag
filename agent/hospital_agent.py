from llm.azure_openai_client import AzureLLM
from rag.hospital_rag import ask_hospital_agent


class HospitalAgent:

    def __init__(self):

        self.llm = AzureLLM()

        self.conversation_history = []

    def chat(self, user_message):

        self.conversation_history.append(
            f"User: {user_message}"
        )

        context = "\n".join(
            self.conversation_history
        )

        prompt = f"""
You are an intelligent hospital AI assistant.

Your job:

1. Understand symptoms
2. Ask dynamic follow-up questions
3. Suggest top 2 possible diseases
4. Suggest medicines if minor
5. Decide if doctor consultation needed
6. Offer appointment booking
ONLY using slots present
in Hospital Context.
Never invent appointments.

Hospital Context:
{ask_hospital_agent(user_message)}

Conversation History:
{context}

Rules:
- Ask follow-up questions ONLY if information is missing.
- Be conversational.
- Do not repeat same questions.
- If enough symptom information exists,
  suggest possible diseases.
- Recommend doctor consultation when required.

Respond naturally.
"""

        response = self.llm.generate(
            prompt
        )

        self.conversation_history.append(
            f"Assistant: {response}"
        )

        return response