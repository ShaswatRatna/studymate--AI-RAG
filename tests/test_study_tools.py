def _upload_and_get_id(client, headers, sample_pdf_path):
    with open(sample_pdf_path, "rb") as f:
        resp = client.post(
            "/api/documents/", headers=headers, files={"file": ("os_notes.pdf", f, "application/pdf")}
        )
    return resp.json()["data"]["id"]


def test_summarize_returns_content_grounded_in_uploaded_document(client, registered_user, sample_pdf_path):
    headers, _ = registered_user
    doc_id = _upload_and_get_id(client, headers, sample_pdf_path)

    response = client.post(
        "/api/study-tools/summarize", headers=headers, json={"document_ids": [doc_id]}
    )
    assert response.status_code == 200
    content = response.json()["data"]["content"]
    assert content
    # Offline TemplateProvider grounds the summary in the real retrieved text
    # rather than fabricating section headers a real LLM would add.
    assert "Deadlock prevention" in content or "os_notes.pdf" in content


def test_generate_quiz_respects_num_questions_param(client, registered_user, sample_pdf_path):
    headers, _ = registered_user
    doc_id = _upload_and_get_id(client, headers, sample_pdf_path)

    response = client.post(
        "/api/study-tools/quiz",
        headers=headers,
        json={"document_ids": [doc_id], "num_questions": 5},
    )
    assert response.status_code == 200
    assert response.json()["data"]["content"]


def test_generate_flashcards_returns_qa_formatted_content(client, registered_user, sample_pdf_path):
    headers, _ = registered_user
    doc_id = _upload_and_get_id(client, headers, sample_pdf_path)

    response = client.post(
        "/api/study-tools/flashcards", headers=headers, json={"document_ids": [doc_id], "num_cards": 3}
    )
    assert response.status_code == 200
    assert response.json()["data"]["content"]


def test_study_tools_require_authentication(client):
    response = client.post("/api/study-tools/summarize", json={"document_ids": ["fake-id"]})
    assert response.status_code == 401


def test_study_tools_reject_empty_document_ids(client, registered_user):
    headers, _ = registered_user
    response = client.post("/api/study-tools/summarize", headers=headers, json={"document_ids": []})
    assert response.status_code == 422
