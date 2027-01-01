TEXT = "Kế hoạch mua sắm thiết bị gồm ba đợt đấu thầu trong tháng bảy."


def _upload(api, headers, kb_id, name="ke-hoach.txt", data=TEXT.encode()):
    return api.client.post(f"/api/knowledge-bases/{kb_id}/documents", files={"file": (name, data)}, headers=headers)


def _search(api, headers, org_id, query="mua sam thiet bi"):
    return api.client.post(f"/api/orgs/{org_id}/search", json={"query": query}, headers=headers).json()


def test_a_private_knowledge_base_is_invisible_until_shared(api, office):
    client, member = api.client, office["member"]
    document = _upload(api, office["owner"], office["kb"]).json()
    api.run_worker()

    assert client.get(f"/api/knowledge-bases/{office['kb']}", headers=member).status_code == 404
    assert client.get(f"/api/documents/{document['id']}", headers=member).status_code == 404
    assert client.get(f"/api/documents/{document['id']}/file", headers=member).status_code == 404
    assert client.get(f"/api/orgs/{office['org']}/documents", headers=member).json()["total"] == 0
    assert _search(api, member, office["org"]) == []
    assert len(_search(api, office["owner"], office["org"])) == 1

    url = f"/api/knowledge-bases/{office['kb']}/members/{office['member_id']}"
    assert client.put(url, json={"role": "viewer"}, headers=office["owner"]).status_code == 204
    assert len(_search(api, member, office["org"])) == 1
    assert client.get(f"/api/documents/{document['id']}/file", headers=member).content == TEXT.encode()


def test_a_viewer_cannot_change_anything(api, office):
    url = f"/api/knowledge-bases/{office['kb']}"
    api.client.put(f"{url}/members/{office['member_id']}", json={"role": "viewer"}, headers=office["owner"])
    document = _upload(api, office["owner"], office["kb"]).json()

    assert _upload(api, office["member"], office["kb"], "khac.txt", b"khac").status_code == 403
    assert api.client.delete(f"/api/documents/{document['id']}", headers=office["member"]).status_code == 403
    assert api.client.delete(url, headers=office["member"]).status_code == 403


def test_outsiders_see_nothing_of_the_organisation(api, office):
    stranger = api.sign_in("stranger@example.com")
    for path in ("knowledge-bases", "documents", "dashboard", "members", "notes", "tasks", "conversations"):
        assert api.client.get(f"/api/orgs/{office['org']}/{path}", headers=stranger).status_code == 404


def test_deleting_a_private_knowledge_base_does_not_reveal_its_name(api, office):
    api.client.delete(f"/api/knowledge-bases/{office['kb']}", headers=office["owner"])
    summary = api.client.get(f"/api/orgs/{office['org']}/dashboard", headers=office["member"]).json()
    assert all(item["targetName"] != "Văn bản" for item in summary["activity"])


def test_the_shared_filter_leaves_out_my_own(api, office):
    api.client.put(
        f"/api/knowledge-bases/{office['kb']}/members/{office['member_id']}",
        json={"role": "viewer"}, headers=office["owner"],
    )
    url = f"/api/orgs/{office['org']}/knowledge-bases?shared=true"
    assert api.client.get(url, headers=office["member"]).json()["total"] == 1
    assert api.client.get(url, headers=office["owner"]).json()["total"] == 0


def test_the_last_owner_cannot_leave(api, office):
    owner_id = api.client.get("/api/me", headers=office["owner"]).json()["user"]["id"]
    url = f"/api/orgs/{office['org']}/members/{owner_id}"
    assert api.client.delete(url, headers=office["owner"]).status_code == 400
    assert api.client.delete(url, headers=office["member"]).status_code == 403
