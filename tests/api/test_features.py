from knowledgehub.modules.chat.services.prompt import plain_markers


def _upload(api, headers, kb_id, name, body):
    files = {"file": (name, body.encode())}
    response = api.client.post(f"/api/knowledge-bases/{kb_id}/documents", files=files, headers=headers)
    return response.json()


def test_only_one_organisation_can_be_set_up(api, office):
    stranger = api.sign_in("stranger@example.com")
    assert api.client.post("/api/orgs", headers=stranger).status_code == 403
    assert api.client.get("/api/me", headers=stranger).json()["organizations"] == []


def test_a_summary_needs_the_right_to_read(api, office):
    document = _upload(api, office["owner"], office["kb"], "quy-che.txt", "Giờ làm việc từ 8 giờ.")
    url = f"/api/documents/{document['id']}/summary"
    assert api.client.post(url, headers=office["owner"]).status_code == 409  # not processed yet
    api.run_worker()

    body = api.client.post(url, headers=office["owner"]).json()
    assert body["summary"] and body["isPartial"] is False
    assert api.client.post(url, headers=office["member"]).status_code == 404


def test_a_question_can_be_limited_to_one_document(api, office):
    owner = office["owner"]
    _upload(api, owner, office["kb"], "a.txt", "Gói thầu thiết bị mở ngày năm tháng bảy.")
    second = _upload(api, owner, office["kb"], "b.txt", "Lịch họp giao ban sáng thứ hai.")
    api.run_worker()
    conversation = api.client.post(
        f"/api/orgs/{office['org']}/conversations", json={"title": "Hỏi"}, headers=owner
    ).json()

    body = {"content": "Gói thầu thiết bị mở ngày nào?", "documentId": second["id"]}
    reply = api.client.post(f"/api/conversations/{conversation['id']}/messages", json=body, headers=owner).text
    sources = reply.split("event: token")[0]
    assert "b.txt" in sources and "a.txt" not in sources


def test_the_activity_log_and_sorting(api, office):
    owner = office["owner"]
    _upload(api, owner, office["kb"], "b.txt", "hai")
    _upload(api, owner, office["kb"], "a.txt", "một dài hơn")
    url = f"/api/orgs/{office['org']}/documents?sort=name"
    assert [item["name"] for item in api.client.get(url, headers=owner).json()["items"]] == ["a.txt", "b.txt"]

    log = f"/api/orgs/{office['org']}/activity"
    names = [item["targetName"] for item in api.client.get(log, headers=owner).json()["items"]]
    assert "a.txt" in names
    # the member cannot read the private knowledge base, so its documents stay out of the log
    seen = api.client.get(log, headers=office["member"]).json()["items"]
    assert "a.txt" not in [item["targetName"] for item in seen]


def test_decorated_citation_numbers_are_understood():
    assert plain_markers("Ngày 05 [G1], xem [Tài liệu 2].") == "Ngày 05 [1], xem [2]."
