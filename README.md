# Hospital Agentic Graph RAG

## Overview
Graph-based healthcare diagnosis assistant using:
- Neo4j Graph Database
- Semantic Vector Search
- Azure OpenAI
- Agentic RAG
- RAGAS Evaluation

## Features
- Semantic symptom retrieval
- Disease prediction
- Doctor recommendation
- Appointment slot retrieval
- Graph-based reasoning
- RAGAS evaluation

## Tech Stack
Python
Neo4j
Azure OpenAI
SentenceTransformers
RAGAS

## Setup

1. Clone repo
2. Install dependencies

pip install -r requirements.txt

3. Create .env

AZURE_OPENAI_API_KEY=
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_DEPLOYMENT=
AZURE_OPENAI_API_VERSION=

NEO4J_URI=
NEO4J_USERNAME=
NEO4J_PASSWORD=

4. Run graph creation

python graph/create_graph.py

5. Run chatbot

python app.py

6. Run evaluation

python -m evaluation.evaluation_rag