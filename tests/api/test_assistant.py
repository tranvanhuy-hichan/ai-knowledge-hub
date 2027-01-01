import io

from docx import Document


def _upload(api, headers, kb_id, name, body):
    files = {"file": (name, body.encode())}
    response = api.client.post(f"/api/knowledge-bases/{kb_id}/documents", files=files, headers=headers)
    return response.json()


def test_a_draft_is_streamed_and_exported_to_word(api, office):
    owner = office["owner"]
    body = {"kind": "Thông báo", "request": "Nghỉ lễ ngày 02 tháng 9"}
    reply = api.client.post(f"/api/orgs/{office['org']}/drafts/write", json=body, headers=owner)
    assert "event: done" in reply.text
    wrong = {"kind": "Thơ", "request": "x"}
    assert api.client.post(f"/api/orgs/{office['org']}/drafts/write", json=wrong, headers=owner).status_code == 400

    exported = api.client.post("/api/drafts/word", json={"content": "Kính gửi\x07 các phòng"}, headers=owner)
    assert Document(io.BytesIO(exported.content)).paragraphs[0].text == "Kính gửi các phòng"


def test_comparing_needs_the_right_to_read_both_documents(api, office):
    owner = office["owner"]
    old = _upload(api, owner, office["kb"], "cu.txt", "Giờ làm việc từ 8 giờ. Nghỉ phép báo trước 3 ngày.")
    new = _upload(api, owner, office["kb"], "moi.txt", "Giờ làm việc từ 8 giờ. Nghỉ phép báo trước 5 ngày.")
    api.run_worker()
    body = {"firstId": old["id"], "secondId": new["id"]}

    result = api.client.post("/api/documents/compare", json=body, headers=owner).json()
    assert result["onlyFirst"] == ["Nghỉ phép báo trước 3 ngày."]
    assert result["onlySecond"] == ["Nghỉ phép báo trước 5 ngày."]
    assert api.client.post("/api/documents/compare", json=body, headers=office["member"]).status_code == 404


def test_statistics_count_only_what_the_user_may_read(api, office):
    _upload(api, office["owner"], office["kb"], "a.txt", "một")
    url = f"/api/orgs/{office['org']}/statistics"
    mine = api.client.get(url, headers=office["owner"]).json()
    assert mine["byType"] == [{"label": "txt", "value": 1}] and mine["totals"]["totalBytes"] > 0
    theirs = api.client.get(url, headers=office["member"]).json()
    assert theirs["byType"] == [] and theirs["totals"]["totalBytes"] == 0
    assert api.client.get(url + "?days=5", headers=office["owner"]).status_code == 400


def test_statistics_over_a_period(api, office):
    owner = office["owner"]
    _upload(api, owner, office["kb"], "a.txt", "Giờ làm việc từ 8 giờ.")
    api.run_worker()
    chat = api.client.post(f"/api/orgs/{office['org']}/conversations", json={"title": "Hỏi"}, headers=owner).json()
    api.client.post(f"/api/conversations/{chat['id']}/messages", json={"content": "Giờ làm việc"}, headers=owner)

    for days, points in ((7, 7), (30, 30), (90, 13), (365, 12)):
        result = api.client.get(f"/api/orgs/{office['org']}/statistics?days={days}", headers=owner).json()
        assert len(result["series"]) in (points, points + 1)
        assert result["series"][-1]["documents"] == 1 and result["series"][-1]["questions"] == 1
    assert result["totals"]["questions"] == {"value": 1, "previous": 0}
    assert result["totals"]["activeUsers"]["value"] == 1
    assert sum(cell["value"] for cell in result["heatmap"]) >= 2


def test_saved_drafts_are_private_and_keep_formatting_in_word(api, office):
    owner = office["owner"]
    url = f"/api/orgs/{office['org']}/drafts"
    html = (
        '<p style="text-align: center"><strong>THÔNG BÁO</strong></p><ul><li><p>Một</p></li></ul>'
        '<table data-borderless="true"><tr><td colwidth="200"><p>Trái</p></td>'
        '<td colwidth="300"><p>Phải</p></td></tr></table>'
    )
    created = api.client.post(url, json={"title": "Nghỉ lễ", "kind": "Thông báo", "content": html}, headers=owner)
    assert created.status_code == 201
    draft = f"/api/drafts/{created.json()['id']}"
    assert api.client.get(url + "?keyword=nghi", headers=owner).json()["total"] == 1
    assert api.client.get(url, headers=office["member"]).json()["total"] == 0
    assert api.client.get(draft, headers=office["member"]).status_code == 404
    assert api.client.patch(draft, json={"title": "Mới", "content": ""}, headers=office["member"]).status_code == 404

    exported = api.client.post("/api/drafts/word", json={"content": html}, headers=owner)
    word = Document(io.BytesIO(exported.content))
    assert word.paragraphs[0].runs[0].bold and word.paragraphs[0].alignment == 1
    assert word.paragraphs[1].text == "• Một"
    assert [cell.text for cell in word.tables[0].rows[0].cells] == ["Trái", "Phải"]

    assert api.client.delete(draft, headers=owner).status_code == 204


def test_rewriting_needs_a_known_action(api, office):
    url = f"/api/orgs/{office['org']}/drafts/rewrite"
    reply = api.client.post(url, json={"action": "formal", "text": "gửi nhé"}, headers=office["owner"])
    assert "event: done" in reply.text
    assert api.client.post(url, json={"action": "x", "text": "a"}, headers=office["owner"]).status_code == 400
