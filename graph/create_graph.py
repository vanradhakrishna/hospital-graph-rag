import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from sentence_transformers import (
    SentenceTransformer
)

from memory.neo4j_client import (
    Neo4jClient
)


db = Neo4jClient()


# Delete old graph
db.query("""
MATCH (n)
DETACH DELETE n
""")

print("Old graph deleted")


query = """
CREATE

(dep1:Department {
    name:'Cardiology'
}),

(dep2:Department {
    name:'Neurology'
}),

(dep3:Department {
    name:'General Medicine'
}),


(doc1:Doctor {
    name:'Dr. John',
    specialization:'Cardiologist'
}),

(doc2:Doctor {
    name:'Dr. Sarah',
    specialization:'Neurologist'
}),

(doc3:Doctor {
    name:'Dr. David',
    specialization:'General Physician'
}),


(slot1:Slot {
    time:'10:00 AM',
    status:'Available'
}),

(slot2:Slot {
    time:'02:00 PM',
    status:'Available'
}),

(slot3:Slot {
    time:'04:00 PM',
    status:'Available'
}),


(dis1:Disease {
    name:'Heart Disease',
    severity:'high',
    consultation_required:true
}),

(dis2:Disease {
    name:'Migraine',
    severity:'medium',
    consultation_required:true
}),

(dis3:Disease {
    name:'Fever',
    severity:'low',
    consultation_required:false
}),


(sym1:Symptom {
    name:'Chest Pain'
}),

(sym2:Symptom {
    name:'Heart Pain'
}),

(sym3:Symptom {
    name:'Chest Tightness'
}),

(sym4:Symptom {
    name:'Chest Pressure'
}),

(sym5:Symptom {
    name:'Shortness of Breath'
}),

(sym6:Symptom {
    name:'Arm Pain'
}),


(sym7:Symptom {
    name:'Headache'
}),

(sym8:Symptom {
    name:'Head Pain'
}),

(sym9:Symptom {
    name:'Dizziness'
}),

(sym10:Symptom {
    name:'Light Sensitivity'
}),

(sym11:Symptom {
    name:'Nausea'
}),


(sym12:Symptom {
    name:'High Temperature'
}),

(sym13:Symptom {
    name:'Fever'
}),

(sym14:Symptom {
    name:'Weakness'
}),

(sym15:Symptom {
    name:'Fatigue'
}),

(sym16:Symptom {
    name:'Chills'
}),


(lab1:Laboratory {
    test_name:'ECG'
}),

(lab2:Laboratory {
    test_name:'MRI Scan'
}),

(lab3:Laboratory {
    test_name:'Blood Test'
}),


(med1:Medicine {
    name:'Aspirin',
    type:'Heart'
}),

(med2:Medicine {
    name:'Paracetamol',
    type:'Pain'
}),

(med3:Medicine {
    name:'Crocin',
    type:'Fever'
}),


(doc1)-[:WORKS_IN]->(dep1),
(doc2)-[:WORKS_IN]->(dep2),
(doc3)-[:WORKS_IN]->(dep3),

(doc1)-[:HAS_SLOT]->(slot1),
(doc2)-[:HAS_SLOT]->(slot2),
(doc3)-[:HAS_SLOT]->(slot3),


(dis1)-[:HAS_SYMPTOM]->(sym1),
(dis1)-[:HAS_SYMPTOM]->(sym2),
(dis1)-[:HAS_SYMPTOM]->(sym3),
(dis1)-[:HAS_SYMPTOM]->(sym4),
(dis1)-[:HAS_SYMPTOM]->(sym5),
(dis1)-[:HAS_SYMPTOM]->(sym6),


(dis2)-[:HAS_SYMPTOM]->(sym7),
(dis2)-[:HAS_SYMPTOM]->(sym8),
(dis2)-[:HAS_SYMPTOM]->(sym9),
(dis2)-[:HAS_SYMPTOM]->(sym10),
(dis2)-[:HAS_SYMPTOM]->(sym11),


(dis3)-[:HAS_SYMPTOM]->(sym12),
(dis3)-[:HAS_SYMPTOM]->(sym13),
(dis3)-[:HAS_SYMPTOM]->(sym14),
(dis3)-[:HAS_SYMPTOM]->(sym15),
(dis3)-[:HAS_SYMPTOM]->(sym16),


(dis1)-[:REQUIRES_TEST]->(lab1),
(dis2)-[:REQUIRES_TEST]->(lab2),
(dis3)-[:REQUIRES_TEST]->(lab3),


(dis1)-[:TREATED_BY]->(med1),
(dis2)-[:TREATED_BY]->(med2),
(dis3)-[:TREATED_BY]->(med3)
"""

db.query(query)

print("Hospital graph created")


print("\nCreating symptom embeddings...")

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

symptoms = db.query("""
MATCH (s:Symptom)
RETURN s.name AS symptom
""")


for item in symptoms:

    symptom = item["symptom"]

    embedding = (
        model.encode(
            symptom
        ).tolist()
    )

    db.query(
        """
        MATCH (s:Symptom {
            name:$symptom
        })

        SET s.embedding =
        $embedding
        """,
        {
            "symptom":
            symptom,

            "embedding":
            embedding
        }
    )

    print(
        f"Embedding created for "
        f"{symptom}"
    )


db.query("""
CREATE VECTOR INDEX
symptom_embedding_index

IF NOT EXISTS

FOR (s:Symptom)

ON (s.embedding)

OPTIONS {
    indexConfig: {
        `vector.dimensions`: 384,
        `vector.similarity_function`: 'cosine'
    }
}
""")


print("\nVector index created")
print("\nSemantic graph setup completed")

db.close()