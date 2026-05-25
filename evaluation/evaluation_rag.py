from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall
)

from datasets import Dataset

from langchain_openai import (
    AzureChatOpenAI,
    AzureOpenAIEmbeddings
)

from config.settings import (
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_DEPLOYMENT,
    AZURE_OPENAI_API_VERSION,
    EMBEDDING_DEPLOYMENT
)

from graph.patient_service import (
    PatientService
)

from agent.hospital_agent import (
    HospitalAgent
)

from evaluation.test_set import (
    test_data
)


# -----------------------------------
# Azure GPT model
# -----------------------------------

azure_llm = AzureChatOpenAI(
    azure_endpoint=
    AZURE_OPENAI_ENDPOINT,

    api_key=
    AZURE_OPENAI_API_KEY,

    deployment_name=
    AZURE_OPENAI_DEPLOYMENT,

    api_version=
    AZURE_OPENAI_API_VERSION,

    temperature=0
)


# -----------------------------------
# Azure Embedding model
# -----------------------------------

azure_embeddings = (
    AzureOpenAIEmbeddings(

        azure_endpoint=
        AZURE_OPENAI_ENDPOINT,

        api_key=
        AZURE_OPENAI_API_KEY,

        deployment=
        EMBEDDING_DEPLOYMENT,

        api_version=
        AZURE_OPENAI_API_VERSION
    )
)


# -----------------------------------
# Services
# -----------------------------------

patient_service = (
    PatientService()
)

agent = (
    HospitalAgent()
)


questions = []
answers = []
contexts = []
ground_truths = []


# -----------------------------------
# Generate responses
# -----------------------------------

for item in test_data:

    question = item[
        "question"
    ]

    print(
        f"\nRunning test: "
        f"{question}"
    )

    # -----------------------------------
    # Semantic disease retrieval
    # -----------------------------------

    diseases = (
        patient_service
        .find_disease(
            [question]
        )
    )

    print(
        "Retrieved diseases:",
        diseases
    )

    retrieved_context = []

    if diseases:

        for disease in diseases:

            disease_name = (
                disease[
                    "disease"
                ]
            )

            severity = (
                disease[
                    "severity"
                ]
            )

            # disease context
            retrieved_context.append(
                f"Disease: "
                f"{disease_name}"
            )

            # -----------------------------------
            # Treatment context
            # -----------------------------------

            treatment = (
                patient_service
                .get_treatment(
                    disease_name
                )
            )

            medicines = (
                treatment.get(
                    "medicines",
                    []
                )
            )

            tests = (
                treatment.get(
                    "tests",
                    []
                )
            )

            for med in medicines:

                if med:

                    retrieved_context.append(
                        f"Medicine: "
                        f"{med}"
                    )

            for test in tests:

                if test:

                    retrieved_context.append(
                        f"Test: "
                        f"{test}"
                    )

            # -----------------------------------
            # Doctor context
            # -----------------------------------

            if (
                patient_service
                .doctor_required(
                    severity
                )
            ):

                department = None

                if disease_name == (
                    "Heart Disease"
                ):
                    department = (
                        "Cardiology"
                    )

                elif disease_name == (
                    "Migraine"
                ):
                    department = (
                        "Neurology"
                    )

                elif disease_name == (
                    "Fever"
                ):
                    department = (
                        "General Medicine"
                    )

                doctors = (
                    patient_service
                    .get_doctors_by_department(
                        department
                    )
                )

                for doctor in doctors:

                    retrieved_context.append(
                        f"Doctor: "
                        f"{doctor.get('doctor')}"
                    )

                    retrieved_context.append(
                        f"Department: "
                        f"{doctor.get('department')}"
                    )

                    slots = doctor.get(
                        "slots",
                        []
                    )

                    for slot in slots:

                        if slot:

                            retrieved_context.append(
                                f"Slot: "
                                f"{slot}"
                            )

    else:

        retrieved_context.append(
            "No disease found"
        )

    print(
        "Retrieved context:"
    )

    print(
        retrieved_context
    )

    # -----------------------------------
    # Generate actual agent response
    # -----------------------------------

    response = (
        agent.chat(
            question
        )
    )

    print(
        "Generated response:"
    )

    print(
        response
    )

    questions.append(
        question
    )

    answers.append(
        str(response)
    )

    contexts.append(
        [
            str(x)
            for x in
            retrieved_context
        ]
    )

    ground_truths.append(
        str(
            item[
                "ground_truth"
            ]
        )
    )


# -----------------------------------
# Dataset
# -----------------------------------

dataset = Dataset.from_dict({

    "question":
    questions,

    "answer":
    answers,

    "contexts":
    contexts,

    "ground_truth":
    ground_truths
})

print(
    "\nDataset created "
    "successfully"
)


# -----------------------------------
# Run RAGAS evaluation
# -----------------------------------

try:

    result = evaluate(

        dataset=dataset,

        metrics=[

            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall
        ],

        llm=azure_llm,

        embeddings=
        azure_embeddings
    )

    print(
        "\nRAG Evaluation "
        "Results:"
    )

    print(result)

except Exception as e:

    print(
        f"\nEvaluation "
        f"failed: {e}"
    )