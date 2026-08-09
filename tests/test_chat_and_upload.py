"""
Full end-to-end tests through the actual HTTP API: upload a real PDF,
confirm it's ingested (chunked, embedded, indexed), then ask a question
and confirm the answer comes back with source citations pointing at the
right file and page. This exercises the entire pipeline documented in
the project brief's example (OS notes -> deadlock prevention -> citation).
"""


def test_upload_document_ingests_and_returns_ready_status(client, registered_user, sample_pdf_path):
    headers, _ = registered_user
    with open(sample_pdf_path, "rb") as f:
        response = client.post(
            "/api/documents/",
            headers=headers,
            files={"file": ("os_notes.pdf", f, "application/pdf")},
        )
    assert response.status_code == 200
    body = response.json()["data"]
    assert body["status"] == "ready"
    assert body["chunk_count"] > 0
    assert body["filename"] == "os_notes.pdf"


def test_upload_rejects_unsupported_file_type(client, registered_user, tmp_path):
    headers, _ = registered_user
    bad_file = tmp_path / "notes.xyz"
    bad_file.write_bytes(b"irrelevant content")
    with open(bad_file, "rb") as f:
        response = client.post(
            "/api/documents/", headers=headers, files={"file": ("notes.xyz", f, "application/octet-stream")}
        )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


def test_upload_requires_authentication(client, sample_txt_path):
    with open(sample_txt_path, "rb") as f:
        response = client.post("/api/documents/", files={"file": ("notes.txt", f, "text/plain")})
    assert response.status_code == 401


def test_list_documents_returns_only_current_users_documents(client, registered_user, sample_txt_path):
    headers, _ = registered_user
    with open(sample_txt_path, "rb") as f:
        client.post("/api/documents/", headers=headers, files={"file": ("dbms_notes.txt", f, "text/plain")})

    response = client.get("/api/documents/", headers=headers)
    assert response.status_code == 200
    docs = response.json()["data"]
    assert len(docs) == 1
    assert docs[0]["filename"] == "dbms_notes.txt"


def test_chat_returns_grounded_answer_with_correct_source_citation(client, registered_user, sample_pdf_path):
    headers, _ = registered_user
    with open(sample_pdf_path, "rb") as f:
        upload_resp = client.post(
            "/api/documents/", headers=headers, files={"file": ("os_notes.pdf", f, "application/pdf")}
        )
    assert upload_resp.json()["data"]["status"] == "ready"

    response = client.post(
        "/api/chat/", headers=headers, json={"question": "Explain deadlock prevention"}
    )
    assert response.status_code == 200
    body = response.json()["data"]
    assert body["answer"]
    assert len(body["sources"]) > 0
    assert body["sources"][0]["filename"] == "os_notes.pdf"
    # This is the concrete claim from the project brief's own example:
    # the deadlock-prevention chunk lives on page 1 of our fixture PDF.
    assert body["sources"][0]["page"] == 1


def test_chat_with_no_documents_says_it_found_nothing(client, registered_user):
    headers, _ = registered_user
    response = client.post("/api/chat/", headers=headers, json={"question": "What is a black hole?"})
    assert response.status_code == 200
    body = response.json()["data"]
    assert "couldn't find" in body["answer"].lower() or "no relevant" in body["answer"].lower()
    assert body["sources"] == []


def test_chat_history_persists_and_returns_previous_qa(client, registered_user, sample_pdf_path):
    headers, _ = registered_user
    with open(sample_pdf_path, "rb") as f:
        client.post("/api/documents/", headers=headers, files={"file": ("os_notes.pdf", f, "application/pdf")})
    client.post("/api/chat/", headers=headers, json={"question": "Explain deadlock prevention"})

    response = client.get("/api/chat/history", headers=headers)
    assert response.status_code == 200
    history = response.json()["data"]
    assert len(history) == 1
    assert history[0]["question"] == "Explain deadlock prevention"
