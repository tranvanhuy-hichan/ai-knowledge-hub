from tests.api.test_permissions import _upload


def _state(api, headers, document):
    return api.client.get(f"/api/documents/{document}/reading", headers=headers)


def _list(api, headers, org, scope="mine"):
    return api.client.get(f"/api/orgs/{org}/readings", headers=headers, params={"scope": scope}).json()["items"]


def test_people_are_asked_to_read_and_their_confirmation_is_kept(api, office):
    owner, member, org, kb = office["owner"], office["member"], office["org"], office["kb"]
    document = _upload(api, owner, kb).json()["id"]
    url = f"/api/documents/{document}/reading"
    body = {"userIds": [office["member_id"]]}

    # the member cannot open the private knowledge base, so cannot be asked either
    assert api.client.post(url, json=body, headers=owner).status_code == 400
    api.client.put(f"/api/knowledge-bases/{kb}/members/{office['member_id']}", json={"role": "viewer"}, headers=owner)
    assert api.client.post(url, json=body, headers=member).status_code == 403
    assert api.client.post(url, json={}, headers=owner).status_code == 204

    unread = f"/api/orgs/{org}/readings/unread"
    assert api.client.get(unread, headers=member).json() == {"count": 1}
    mine = _list(api, member, org)
    assert [(item["documentId"], item["readAt"]) for item in mine] == [(document, None)]
    # the list of who has read is not for readers
    assert (_state(api, member, document).json()["isMine"], _state(api, member, document).json()["recipients"]) == (
        True, []
    )
    assert api.client.post(f"{url}/confirm", headers=member).status_code == 204
    assert api.client.get(unread, headers=member).json() == {"count": 0}
    sent = _list(api, owner, org, "sent")
    assert (sent[0]["readCount"], sent[0]["total"]) == (1, 1)
    assert _state(api, owner, document).json()["recipients"][0]["readAt"] is not None

    assert api.client.delete(url, headers=owner).status_code == 204
    assert _list(api, member, org) == []
