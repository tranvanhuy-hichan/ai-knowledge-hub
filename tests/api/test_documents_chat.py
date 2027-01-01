import io
import json

from docx import Document as WordDocument

from tests.api.test_permissions import TEXT, _search, _upload


def _ask(api, headers, conversation_id, question):
    url = f"/api/conversations/{conversation_id}/messages"
    events = []
    for block in api.client.post(url, json={"content": question}, headers=headers).text.strip().split("\n\n"):
        name, data = block.split("\n", 1)
        events.append((name.removeprefix("event: "), json.loads(data.removeprefix("data: "))))
    return events


def test_upload_is_checked(api, office):
    owner, kb = office["owner"], office["kb"]
    assert _upload(api, owner, kb, "gia.pdf", b"khong phai pdf").status_code == 415
    assert _upload(api, owner, kb, "chay.exe", b"MZ").status_code == 415
    assert _upload(api, owner, kb, "rong.txt", b"").status_code == 400
    assert _upload(api, owner, kb, "to.txt", b"a" * (1024 * 1024 + 1)).status_code == 413
    assert _upload(api, owner, kb).status_code == 201
    assert _upload(api, owner, kb).status_code == 409


def test_a_word_file_is_read_through_libreoffice(api, office):
    word = WordDocument()
    word.add_paragraph(TEXT)
    buffer = io.BytesIO()
    word.save(buffer)
    document = _upload(api, office["owner"], office["kb"], "ke-hoach.docx", buffer.getvalue()).json()
    api.run_worker()

    url = f"/api/documents/{document['id']}"
    saved = api.client.get(url, headers=office["owner"]).json()
    assert (saved["status"], saved["pageCount"]) == ("ready", 1)
    assert _search(api, office["owner"], office["org"])[0]["pageNumber"] == 1

    preview = api.client.get(f"{url}/preview", headers=office["owner"])
    assert preview.headers["content-type"] == "application/pdf"
    assert preview.content.startswith(b"%PDF")
    # a private knowledge base: the plain member must not see the original
    assert api.client.get(f"{url}/preview", headers=office["member"]).status_code == 404


def test_delete_removes_from_search_and_a_file_without_text_fails(api, office):
    owner = office["owner"]
    document = _upload(api, owner, office["kb"]).json()
    blank = _upload(api, owner, office["kb"], "trang.txt", b"   \n ").json()
    api.run_worker()
    assert api.client.get(f"/api/documents/{blank['id']}", headers=owner).json()["status"] == "failed"

    api.client.delete(f"/api/documents/{document['id']}", headers=owner)
    assert _search(api, owner, office["org"]) == []


def test_answers_cite_only_real_passages_and_hide_when_access_is_lost(api, office):
    client, member = api.client, office["member"]
    share = f"/api/knowledge-bases/{office['kb']}/members/{office['member_id']}"
    client.put(share, json={"role": "viewer"}, headers=office["owner"])
    _upload(api, office["owner"], office["kb"])
    api.run_worker()
    conversation = client.post(
        f"/api/orgs/{office['org']}/conversations", json={"title": "Hỏi"}, headers=member
    ).json()

    events = _ask(api, member, conversation["id"], "Mua sắm thiết bị mấy đợt?")
    assert [name for name, _ in events] == ["sources", "token", "token", "token", "done"]
    assert events[-1][1]["citations"] == [1]  # [9] points at nothing

    client.delete(share, headers=office["owner"])
    messages = client.get(f"/api/conversations/{conversation['id']}/messages", headers=member).json()["items"]
    assert messages[1]["isHidden"] is True
    assert messages[1]["citations"] == []
    assert "Theo tài liệu" not in messages[1]["content"]


def test_without_a_matching_passage_the_model_is_not_asked(api, office):
    conversation = api.client.post(
        f"/api/orgs/{office['org']}/conversations", json={"title": "Hỏi"}, headers=office["owner"]
    ).json()
    events = _ask(api, office["owner"], conversation["id"], "Giá vàng hôm nay?")
    assert events[1][1]["text"].startswith("Không tìm thấy")
    assert api.container.answers._model.calls == []


def test_notes_tasks_and_dashboard(api, office):
    client, owner, member, org = api.client, office["owner"], office["member"], office["org"]
    note = client.post(f"/api/orgs/{org}/notes", json={"title": "Họp tổ", "content": "x"}, headers=owner).json()
    assert client.get(f"/api/notes/{note['id']}", headers=member).status_code == 404
    assert client.get(f"/api/orgs/{org}/notes?keyword=hop to", headers=owner).json()["total"] == 1
    # a pinned note comes first, and markup is not searched
    body = {"title": "Ghim", "content": "<p><strong>ngân sách</strong></p>", "isPinned": True, "color": "teal"}
    assert client.post(f"/api/orgs/{org}/notes", json=body, headers=owner).status_code == 201
    client.post(f"/api/orgs/{org}/notes", json={"title": "Mới hơn", "content": ""}, headers=owner)
    assert client.get(f"/api/orgs/{org}/notes", headers=owner).json()["items"][0]["title"] == "Ghim"
    assert client.get(f"/api/orgs/{org}/notes?keyword=strong", headers=owner).json()["total"] == 0
    bad = {"title": "x", "color": "nope"}
    assert client.post(f"/api/orgs/{org}/notes", json=bad, headers=owner).status_code == 400

    body = {"name": "Soạn kế hoạch", "assigneeId": office["member_id"]}
    task = client.post(f"/api/orgs/{org}/tasks", json=body, headers=owner).json()
    moved = client.post(f"/api/tasks/{task['id']}/move", json={"state": "doing"}, headers=member)
    assert moved.json()["state"] == "doing"
    assert client.delete(f"/api/tasks/{task['id']}", headers=member).status_code == 403

    summary = client.get(f"/api/orgs/{org}/dashboard", headers=member).json()
    assert summary["counts"] == {"knowledgeBases": 0, "documents": 0, "conversations": 0, "openTasks": 1}
