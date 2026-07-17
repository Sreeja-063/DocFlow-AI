# DocFlow-AI

> AI-powered document parsing, versioning, and QA test case generation using FastAPI, SQLite, MongoDB, and Groq LLM.

---

## Overview

DocFlow-AI is an AI-powered backend application that converts technical PDF documents into a structured hierarchy, manages document versions, generates QA test cases using an LLM, and automatically detects stale test cases whenever a document is updated.

The project was built as part of an AI Engineering Internship assignment.

---

## Features

- PDF parsing with PyMuPDF
- Automatic document hierarchy creation
- SQLite-based document version management
- MongoDB storage for generated test cases
- AI-powered test case generation using Groq LLM
- Automatic staleness detection after document updates
- REST APIs using FastAPI
- Swagger API documentation

---

## Tech Stack

| Technology | Purpose |
|------------|---------|
| FastAPI | REST API Framework |
| SQLAlchemy | ORM |
| SQLite | Document hierarchy & version storage |
| MongoDB | Test case storage |
| Groq API | LLM-based test case generation |
| PyMuPDF | PDF parsing |
| Pydantic | Data validation |

---

# Project Structure

```
DocFlow-AI/
│
├── app/
│   ├── api/
│   │   ├── documents.py
│   │   ├── sections.py
│   │   ├── staleness.py
│   │   ├── testcases.py
│   │   └── deps.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   ├── db/
│   │   ├── sqlite/
│   │   └── mongo/
│   │
│   ├── schemas/
│   │
│   ├── services/
│   │   ├── parser/
│   │   ├── hierarchy_builder/
│   │   ├── version_manager/
│   │   ├── staleness_engine/
│   │   └── llm/
│   │
│   └── main.py
│
├── scripts/
├── requirements.txt
├── README.md
└── .gitignore
```

---

# Installation

## Clone Repository

```bash
git clone https://github.com/Sreeja-063/DocFlow-AI.git

cd DocFlow-AI
```

---

## Create Virtual Environment

### Windows

```bash
python -m venv venv

venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment Variables

Create a `.env` file.

Example:

```env
GROQ_API_KEY=your_groq_api_key

MONGO_URI=mongodb://localhost:27017

MONGO_DB_NAME=docflow_ai

DATABASE_URL=sqlite:///./docflow.db
```

---

## Run the Application

```bash
uvicorn app.main:app --reload
```

Application:

```
http://127.0.0.1:8000
```

Swagger Documentation:

```
http://127.0.0.1:8000/docs
```

---

# API Endpoints

## Documents

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | /documents/{document_id}/versions | Upload new document version |

---

## Sections

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | /sections | List document sections |
| GET | /sections/node/{node_id} | View section details |

---

## Test Cases

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | /testcases/generate | Generate AI test cases |
| GET | /testcases | Retrieve generated test cases |

---

## Staleness

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | /staleness/documents/{document_id}/report | View staleness report |
| GET | /staleness/testcases | Filter test cases |
| PATCH | /staleness/testcases/{id}/review | Review stale test case |

---

## Health

| Method | Endpoint |
|---------|----------|
| GET | / |
| GET | /health |

---

# Workflow

```
PDF Upload
      │
      ▼
PDF Parser
      │
      ▼
Hierarchy Builder
      │
      ▼
SQLite Storage
      │
      ▼
Generate Test Cases (Groq)
      │
      ▼
Store Test Cases (MongoDB)
      │
      ▼
Upload New Version
      │
      ▼
Version Comparison
      │
      ▼
Staleness Engine
      │
      ▼
Valid / Stale / Orphaned
```

---

# Database Design

## SQLite

Stores

- Documents
- Versions
- Nodes
- Selections

Provides

- Document hierarchy
- Version history
- Parent-child relationships
- Content hashes

---

## MongoDB

Stores

- Generated test cases
- AI output
- Traceability
- Staleness status
- Diff summary

---

# Staleness Detection

Each generated test case stores

- section_path
- source_hash

Whenever a new document version is uploaded

1. Previous version is loaded from SQLite
2. New version is parsed
3. Version Manager compares both versions
4. Modified sections are identified
5. Test cases are evaluated
6. MongoDB is updated automatically

Possible statuses:

- Valid
- Stale
- Orphaned

---

# Example API Flow

### Upload Version 1

```bash
POST /documents/1/versions
```

↓

Hierarchy stored in SQLite

↓

Generate Test Cases

↓

Stored in MongoDB

↓

Upload Version 2

↓

Automatic Staleness Detection

↓

View Report

```bash
GET /staleness/documents/1/report
```

---

# Future Improvements

- OCR support for scanned PDFs
- Semantic similarity using embeddings
- Authentication (JWT)
- Docker deployment
- Background task queue (Celery)
- React frontend
- Test case regeneration
- Advanced section matching

---

# License

This project was developed as part of an AI Engineering Internship Assignment.

---

# Author

**Sreeja Donthula**

GitHub:
https://github.com/Sreeja-063

---

## Acknowledgements

- FastAPI
- SQLAlchemy
- MongoDB
- PyMuPDF
- Groq
- Pydantic