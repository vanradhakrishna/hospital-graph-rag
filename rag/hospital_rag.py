from graph.patient_service import PatientService
from llm.azure_openai_client import AzureLLM


llm = AzureLLM()
patient_service = PatientService()


def ask_hospital_agent(patient_symptoms):

    diseases = patient_service.find_disease(
        patient_symptoms
    )

    if not diseases:
        return "No disease found."

    response = []

    response.append(
        f"Symptoms: {', '.join(patient_symptoms)}"
    )

    response.append("Possible diseases:")

    for d in diseases:

        disease_name = d["disease"]

        treatment = patient_service.get_treatment(
            disease_name
        )

        response.append(f"\nDisease: {disease_name}")

        response.append(
            f"Medicines: {', '.join(treatment['medicines'])}"
        )

        response.append(
            f"Lab tests: {', '.join(treatment['tests'])}"
        )

        if patient_service.doctor_required(
                d["severity"]):

            doctors = (
                patient_service
                .get_available_doctors()
            )

            response.append(
                "\nDoctor consultation recommended:"
            )

            for doctor in doctors:

                response.append(
                    f"{doctor['doctor']} "
                    f"({doctor['department']}) "
                    f"Available slots: "
                    f"{doctor['slots']}"
                )

    final_context = "\n".join(response)

    prompt = f"""
You are a hospital assistant.

ONLY answer using the provided context.

Do NOT hallucinate.
Do NOT add medical advice
outside the context.

Context:
{final_context}

Instructions:
1. Suggest top diseases only from context
2. Mention medicines only from context
3. Mention tests only from context
4. Mention doctor consultation only if available
5. Keep answer short and factual

Answer:
"""

    return llm.generate(prompt)