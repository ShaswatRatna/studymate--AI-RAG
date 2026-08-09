"""
Shared pytest fixtures.

Sets test-mode environment variables BEFORE any backend module is
imported (config.py reads them eagerly at import time), then provides a
TestClient wired to an in-memory mongomock database and an isolated
temp directory for uploads/vector store — so tests never touch a real
MongoDB instance or leave FAISS index files behind.
"""

import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

os.environ["ENVIRONMENT"] = "test"
os.environ["JWT_SECRET_KEY"] = "test-secret-key-not-for-production"
os.environ["MONGODB_DB_NAME"] = "studymate_test"
os.environ["EMBEDDING_MODEL_NAME"] = "deterministic"
os.environ["LLM_PROVIDER"] = "openai"  # no key set -> get_llm_provider() falls back to TemplateProvider

import mongomock
import pytest
from fastapi.testclient import TestClient

from app import app
from database.mongodb import get_db


@pytest.fixture()
def mongo_db(tmp_path, monkeypatch):
    """Fresh in-memory Mongo + isolated vector store dir for every test."""
    monkeypatch.setenv("VECTOR_STORE_PATH", str(tmp_path / "vectorstore"))
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "documents"))

    from config import get_settings

    get_settings.cache_clear()

    fake_db = mongomock.MongoClient().db
    fake_db.users.create_index("email", unique=True)
    app.dependency_overrides[get_db] = lambda: fake_db
    yield fake_db
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture()
def client(mongo_db):
    return TestClient(app)


@pytest.fixture()
def registered_user(client):
    """Registers a user and returns (auth_headers, user_id)."""
    response = client.post(
        "/api/auth/register",
        json={"name": "Aizen", "email": "aizen@example.com", "password": "SuperSecret123"},
    )
    body = response.json()
    token = body["data"]["access_token"]
    user_id = body["data"]["user"]["id"]
    return {"Authorization": f"Bearer {token}"}, user_id


@pytest.fixture()
def sample_pdf_path(tmp_path):
    """A real, valid 2-page PDF with actual extractable text — not a mock."""
    from reportlab.pdfgen import canvas

    pdf_path = tmp_path / "os_notes.pdf"
    c = canvas.Canvas(str(pdf_path))
    c.drawString(100, 700, "Operating Systems Notes - Unit 3")
    c.drawString(100, 680, "Deadlock prevention eliminates one of the four")
    c.drawString(100, 660, "necessary conditions: mutual exclusion, hold and wait,")
    c.drawString(100, 640, "no preemption, or circular wait.")
    c.showPage()
    c.drawString(100, 700, "Paging is a memory management technique that")
    c.drawString(100, 680, "eliminates the need for contiguous allocation of")
    c.drawString(100, 660, "physical memory, avoiding fragmentation issues.")
    c.showPage()
    c.save()
    return pdf_path


@pytest.fixture()
def sample_txt_path(tmp_path):
    txt_path = tmp_path / "dbms_notes.txt"
    txt_path.write_text(
        "Normalization in DBMS is the process of organizing data to reduce "
        "redundancy and improve data integrity. The main normal forms are "
        "1NF, 2NF, 3NF, and BCNF."
    )
    return txt_path
