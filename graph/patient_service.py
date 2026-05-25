from memory.neo4j_client import (
    Neo4jClient
)

from graph.graph_retriever import (
    GraphRetriever
)


class PatientService:

    def __init__(self):

        self.db = Neo4jClient()

        self.graph_retriever = (
            GraphRetriever()
        )

    def find_disease(
        self,
        symptoms
    ):

        user_query = " ".join(
            symptoms
        )

        retrieved_symptoms = (
            self.graph_retriever
            .retrieve_similar_symptoms(
                user_query
            )
        )

        matched_symptoms = []

        print(
            "\nSemantic scores:"
        )

        for item in retrieved_symptoms:

            similarity_score = (
                item["score"]
            )

            symptom_name = (
                item["symptom"]
            )

            print(
                symptom_name,
                similarity_score
            )

            # Strong threshold
            if similarity_score > 0.75:

                matched_symptoms.append(
                    symptom_name
                )

        # Fallback:
        # take best semantic match
        if (
            not matched_symptoms
            and
            retrieved_symptoms
        ):

            matched_symptoms.append(
                retrieved_symptoms[0][
                    "symptom"
                ]
            )

        print(
            "\nMatched symptoms:"
        )

        print(
            matched_symptoms
        )

        if not matched_symptoms:

            return []

        symptom_string = (
            "["
            +
            ",".join(
                [
                    f"'{s.lower()}'"
                    for s
                    in matched_symptoms
                ]
            )
            +
            "]"
        )

        query = f"""
        MATCH
        (d:Disease)
        -[:HAS_SYMPTOM]->
        (s:Symptom)

        WHERE
        toLower(s.name)
        IN {symptom_string}

        WITH d,
        count(s)
        AS symptom_match_count

        RETURN
        d.name AS disease,
        d.severity AS severity,
        symptom_match_count

        ORDER BY
        symptom_match_count DESC

        LIMIT 2
        """

        results = self.db.query(
            query
        )

        print(
            "\nDisease results:"
        )

        print(
            results
        )

        return results

    def get_treatment(
        self,
        disease_name
    ):

        query = f"""
        MATCH
        (d:Disease {{
            name:
            '{disease_name}'
        }})

        OPTIONAL MATCH
        (d)-[:REQUIRES_TEST]->
        (l:Laboratory)

        OPTIONAL MATCH
        (d)-[:TREATED_BY]->
        (m:Medicine)

        RETURN
        d.name AS disease,

        collect(
            DISTINCT
            l.test_name
        ) AS tests,

        collect(
            DISTINCT
            m.name
        ) AS medicines
        """

        result = self.db.query(
            query
        )

        return (
            result[0]
            if result
            else {}
        )

    def doctor_required(
        self,
        severity
    ):

        severe_conditions = [
            "high",
            "medium"
        ]

        return (
            severity.lower()
            in severe_conditions
        )

    def get_available_doctors(
        self
    ):

        query = """
        MATCH
        (d:Doctor)
        -[:WORKS_IN]->
        (dep:Department)

        OPTIONAL MATCH
        (d)-[:HAS_SLOT]->
        (slot:Slot)

        RETURN
        d.name AS doctor,
        dep.name AS department,
        collect(
            slot.time
        ) AS slots
        """

        return self.db.query(
            query
        )

    def get_doctors_by_department(
        self,
        department_name
    ):

        query = f"""
        MATCH
        (d:Doctor)
        -[:WORKS_IN]->
        (dep:Department)

        OPTIONAL MATCH
        (d)-[:HAS_SLOT]->
        (slot:Slot)

        WHERE
        toLower(dep.name)
        CONTAINS
        toLower(
            '{department_name}'
        )

        RETURN
        d.name AS doctor,
        dep.name AS department,
        collect(
            slot.time
        ) AS slots
        """

        return self.db.query(
            query
        )