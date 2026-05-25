from memory.neo4j_client import Neo4jClient


db = Neo4jClient()

query = """
RETURN 'Neo4j connected successfully' AS message
"""

result = db.query(query)

print(result)

db.close()