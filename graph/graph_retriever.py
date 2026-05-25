from sentence_transformers import (
    SentenceTransformer
)

from memory.neo4j_client import (
    Neo4jClient
)


class GraphRetriever:

    def __init__(self):

        self.db = Neo4jClient()

        self.embedding_model = (
            SentenceTransformer(
                "all-MiniLM-L6-v2"
            )
        )

    def retrieve_similar_symptoms(
        self,
        user_query,
        top_k=3
    ):

        query_embedding = (
            self.embedding_model
            .encode(user_query)
            .tolist()
        )

        query = """
        CALL db.index.vector.queryNodes(
            'symptom_embedding_index',
            $top_k,
            $embedding
        )

        YIELD node, score

        WITH node, score

        RETURN
        node.name AS symptom,
        score

        ORDER BY score DESC
        """

        results = self.db.query(
            query,
            {
                "embedding":
                query_embedding,

                "top_k":
                top_k
            }
        )

        print(
            "\nSemantic matches:"
        )

        print(results)

        return results