def _account(api, office, email, role="member"):
    body = {"email": email, "fullName": "Người Mới", "password": "mat-khau-123", "role": role}
    return api.client.post(f"/api/orgs/{office['org']}/accounts", json=body, headers=office["owner"])


def _login(api, email, password):
    return api.client.post("/api/auth/password", json={"email": email, "password": password})


def test_an_admin_makes_accounts_and_only_admins_can(api, office):
    created = _account(api, office, "an@example.com")
    assert created.status_code == 201
    assert _account(api, office, "an@example.com").status_code == 400
    assert _login(api, "an@example.com", "sai-mat-khau").status_code == 401
    token = _login(api, "an@example.com", "mat-khau-123").json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    body = {"email": "x@example.com", "fullName": "X", "password": "mat-khau-123"}
    assert api.client.post(f"/api/orgs/{office['org']}/accounts", json=body, headers=headers).status_code == 403
    # a code on screen must not open an account that has a password
    code = api.client.post("/api/auth/email-code", json={"email": "an@example.com"}).json()
    assert code["devCode"] is None

    url = f"/api/orgs/{office['org']}/members/{created.json()['userId']}/password"
    assert api.client.put(url, json={"password": "moi-hon-456"}, headers=office["owner"]).status_code == 204
    assert _login(api, "an@example.com", "moi-hon-456").status_code == 200


def test_access_to_knowledge_bases_is_granted_per_account(api, office):
    url = f"/api/orgs/{office['org']}/members/{office['member_id']}/knowledge-bases"
    assert api.client.get(url, headers=office["member"]).status_code == 403
    kb = f"/api/knowledge-bases/{office['kb']}"
    assert api.client.get(kb, headers=office["member"]).status_code == 404

    grant = {"grants": [{"kbId": office["kb"], "role": "viewer"}]}
    assert api.client.put(url, json=grant, headers=office["owner"]).json()[0]["role"] == "viewer"
    assert api.client.get(kb, headers=office["member"]).status_code == 200
    unread = f"/api/orgs/{office['org']}/notifications/unread"
    assert api.client.get(unread, headers=office["member"]).json() == {"count": 1}

    revoke = {"grants": [{"kbId": office["kb"], "role": ""}]}
    api.client.put(url, json=revoke, headers=office["owner"])
    assert api.client.get(kb, headers=office["member"]).status_code == 404


def test_a_task_goes_from_the_giver_to_the_doer_and_back(api, office):
    owner, member, org = office["owner"], office["member"], office["org"]
    body = {"name": "Rà soát hồ sơ", "assigneeId": office["member_id"], "priority": "urgent"}
    task = api.client.post(f"/api/orgs/{org}/tasks", json=body, headers=owner).json()
    url = f"/api/tasks/{task['id']}"
    mine = api.client.get(url, headers=member).json()
    assert mine["moves"] == ["doing", "review"] and not mine["canEdit"]
    assert api.client.post(f"{url}/move", json={"state": "done"}, headers=member).status_code == 403

    progress = f"{url}/progress"
    assert api.client.post(progress, json={"progress": 40, "note": "Đã đọc"}, headers=member).json()["state"] == "doing"
    assert api.client.post(progress, json={"progress": 30, "note": "Lùi"}, headers=member).status_code == 400
    assert api.client.post(f"{url}/move", json={"state": "review"}, headers=member).status_code == 400
    api.client.post(f"{url}/move", json={"state": "review", "note": "Đã xong"}, headers=member)

    # sending it back needs a reason
    assert api.client.post(f"{url}/move", json={"state": "doing"}, headers=owner).status_code == 400
    api.client.post(f"{url}/move", json={"state": "doing", "note": "Thiếu phụ lục"}, headers=owner)
    api.client.post(f"{url}/move", json={"state": "review", "note": "Đã bổ sung"}, headers=member)
    done = api.client.post(f"{url}/move", json={"state": "done"}, headers=owner).json()
    assert done["state"] == "done" and done["progress"] == 100 and len(done["history"]) == 6

    inbox = f"/api/orgs/{org}/notifications"
    assert api.client.get(inbox, headers=member).json()["total"] == 3
    api.client.post(f"{inbox}/read-all", headers=member)
    assert api.client.get(f"{inbox}/unread", headers=member).json() == {"count": 0}


def test_tasks_and_their_files_are_hidden_from_others(api, office):
    owner, member, org = office["owner"], office["member"], office["org"]
    task = api.client.post(f"/api/orgs/{org}/tasks", json={"name": "Việc riêng"}, headers=owner).json()
    url = f"/api/tasks/{task['id']}"
    attached = api.client.post(f"{url}/files", files={"file": ("a.txt", b"noi dung")}, headers=owner).json()
    file_url = f"{url}/files/{attached['files'][0]['id']}"
    assert api.client.get(file_url, headers=owner).content == b"noi dung"

    assert api.client.get(f"/api/orgs/{org}/tasks", headers=member).json()["total"] == 0
    assert api.client.get(url, headers=member).status_code == 404
    assert api.client.get(file_url, headers=member).status_code == 404
    # nor does the activity log give the name away
    log = api.client.get(f"/api/orgs/{org}/activity", headers=member).json()["items"]
    assert "Việc riêng" not in [item["targetName"] for item in log]
    # a member gives tasks only to themselves
    body = {"name": "Giao sếp", "assigneeId": task["assigneeId"]}
    assert api.client.post(f"/api/orgs/{org}/tasks", json=body, headers=member).status_code == 403
