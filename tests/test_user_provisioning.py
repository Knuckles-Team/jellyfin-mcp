"""CONN-JELLYFIN-MCP-R008: ensure a user exists with least privilege."""

import asyncio
import os
from unittest.mock import MagicMock, patch

import pytest
import requests
from scion_sdk.exceptions import RefusalError

from jellyfin_mcp.api_client import Api

# The recorded server's user routes. Jellyfin serves users under /Users;
# they are the HTTP routes the client calls, held as endpoint_* names.
endpoint_new_user = "/Users/New"
endpoint_user_two_policy = "/Users/user-2/Policy"


class RecordedJellyfin(Api):
    """The Jellyfin server as a recorded fixture: state behind one request method."""

    def __init__(self):
        self.writes: list[tuple[str, str, dict | None]] = []
        self.users: list[dict] = [
            {
                "Id": "user-admin",
                "Name": "admin-one",
                "Policy": {"IsAdministrator": True, "IsDisabled": False},
            }
        ]
        self.folders = {
            "Items": [
                {"Name": "Music", "ItemId": "lib-music"},
                {"Name": "Movies", "ItemId": "lib-movies"},
            ]
        }
        self.sso_configs: dict[str, dict] = {
            "Authentik": {"CanonicalLinks": {"person-two-idp": "user-2"}}
        }
        self.refuse_admin_writes = False

    def request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        data: dict | None = None,
        json_data: dict | None = None,
    ):
        if method == "GET" and endpoint == "/Users":
            return [dict(user, Policy=dict(user["Policy"])) for user in self.users]
        if method == "GET" and endpoint == "/Library/VirtualFolders":
            return self.folders
        if method == "GET" and endpoint == "/sso/OID/Get":
            if not self.sso_configs:
                raise requests.HTTPError(
                    "404 Not Found", response=MagicMock(status_code=404)
                )
            return {
                name: dict(config, CanonicalLinks=dict(config["CanonicalLinks"]))
                for name, config in self.sso_configs.items()
            }
        if self.refuse_admin_writes and method == "POST":
            raise requests.HTTPError(
                "403 Client Error: Forbidden", response=MagicMock(status_code=403)
            )
        if method == "POST" and endpoint == endpoint_new_user:
            created = {
                "Id": f"user-{len(self.users) + 1}",
                "Name": json_data["Name"],
                "Policy": {"IsAdministrator": False, "IsDisabled": False},
            }
            self.users.append(created)
            self.writes.append((method, endpoint, json_data))
            return dict(created, Policy=dict(created["Policy"]))
        if method == "POST" and endpoint.endswith("/Policy"):
            user_id = endpoint[len("/Users/") : -len("/Policy")]
            user = next(u for u in self.users if u["Id"] == user_id)
            user["Policy"] = dict(json_data)
            self.writes.append((method, endpoint, json_data))
            return {}
        raise AssertionError(f"unexpected request: {method} {endpoint}")


@pytest.mark.spec("CONN-JELLYFIN-MCP-R008")
# spec: CONN-JELLYFIN-MCP-R008
def test_ensure_user_is_idempotent_least_privilege_and_credential_free() -> None:
    """The ensured user holds the non-administrator policy and nothing else.

    The confirmation gate holds the write until the call confirms, a repeat
    call changes nothing, and every typed refusal of the row fires.
    """
    from fastmcp import Client, FastMCP
    from scion_sdk.mcp.method_tools import register_method_tools

    from jellyfin_mcp.api.api_client_user import UserClient

    server = RecordedJellyfin()
    mcp = FastMCP("jellyfin-under-test")
    register_method_tools(mcp, UserClient, lambda: server, prefix="jellyfin")

    async def call(arguments: dict):
        async with Client(mcp) as client:
            return (
                await client.call_tool("jellyfin_ensure_user", arguments)
            ).structured_content

    # An unapproved call changes nothing: the gate holds the write.
    unconfirmed = asyncio.run(call({"name": "person-one", "libraries": ["Music"]}))
    assert server.writes == []
    assert unconfirmed["cancelled"] is True

    # Confirmed: the user is created once with the least-privilege policy.
    result = asyncio.run(
        call({"name": "person-one", "libraries": ["Music"], "confirm": True})
    )
    assert result["created"] is True
    assert result["changed"] is True
    assert [endpoint for _, endpoint, _ in server.writes] == [
        endpoint_new_user,
        endpoint_user_two_policy,
    ]
    policy = server.users[1]["Policy"]
    assert policy["IsAdministrator"] is False and policy["EnabledFolders"] == [
        "lib-music"
    ]
    assert policy["EnableAllDevices"] is False
    assert policy["EnableLiveTvAccess"] is False
    assert policy["EnableContentDeletion"] is False
    assert policy["EnableContentDownloading"] is False
    assert policy["EnablePublicSharing"] is False
    assert policy["EnableRemoteControlOfOtherUsers"] is False
    assert policy["EnableSharedDeviceControl"] is False
    # No credential: the create body carries the name only and the result none.
    assert server.writes[0][2] == {"Name": "person-one"}
    assert "password" not in str(result).casefold()

    # A second call with the same arguments changes nothing and says so.
    repeat = asyncio.run(
        call({"name": "person-one", "libraries": ["Music"], "confirm": True})
    )
    assert repeat["changed"] is False
    assert len(server.writes) == 2
    assert "nothing changed" in repeat["message"]

    # The disabled flag sets IsDisabled; a later call without it enables again.
    asyncio.run(
        call(
            {
                "name": "person-one",
                "libraries": ["Music"],
                "disabled": True,
                "confirm": True,
            }
        )
    )
    assert server.users[1]["Policy"]["IsDisabled"] is True
    enabled = asyncio.run(
        call({"name": "person-one", "libraries": ["Music"], "confirm": True})
    )
    assert enabled["changed"] is True
    assert server.users[1]["Policy"]["IsDisabled"] is False

    # No library name means the operator default set; none means no library.
    with patch.dict(os.environ, {"JELLYFIN_DEFAULT_LIBRARIES": "Music"}):
        defaulted = asyncio.run(call({"name": "person-two", "confirm": True}))
    assert defaulted["libraries"] == ["Music"]
    assert server.users[2]["Policy"]["EnabledFolders"] == ["lib-music"]
    with patch.dict(os.environ, {"JELLYFIN_DEFAULT_LIBRARIES": ""}):
        bare = server.ensure_user("person-three")
    assert bare["libraries"] == []
    assert server.users[3]["Policy"]["EnabledFolders"] == []

    # The typed refusals of the row.
    with pytest.raises(RefusalError) as invalid:
        server.ensure_user("   ")
    assert invalid.value.reason == "USER_NAME_INVALID"

    with pytest.raises(RefusalError) as unknown:
        server.ensure_user("person-four", libraries=["Podcasts"])
    assert unknown.value.reason == "LIBRARY_UNKNOWN"

    with pytest.raises(RefusalError) as admin:
        server.ensure_user("admin-one")
    assert admin.value.reason == "USER_EXISTS_ADMIN"

    server.refuse_admin_writes = True
    with pytest.raises(RefusalError) as refused:
        server.ensure_user("person-five")
    assert refused.value.reason == "ADMIN_REFUSED"


@pytest.mark.spec("CONN-JELLYFIN-MCP-R009")
# spec: CONN-JELLYFIN-MCP-R009
def test_find_user_by_name_and_by_link_and_refuses_email() -> None:
    """The one matching user is returned; email and ambiguity refuse.

    The name match folds case, the link match reads the plugin's canonical
    links, and a lookup by email refuses without ever guessing.
    """
    from fastmcp import Client, FastMCP
    from scion_sdk.mcp.method_tools import register_method_tools

    from jellyfin_mcp.api.api_client_user import UserClient

    server = RecordedJellyfin()
    server.users.extend(
        [
            {
                "Id": "user-1",
                "Name": "person-one",
                "Policy": {
                    "IsAdministrator": False,
                    "IsDisabled": False,
                    "EnabledFolders": ["lib-music"],
                    "EnableAllFolders": False,
                },
            },
            {
                "Id": "user-2",
                "Name": "Person-Two",
                "Policy": {
                    "IsAdministrator": False,
                    "IsDisabled": True,
                    "EnabledFolders": [],
                    "EnableAllFolders": True,
                },
            },
        ]
    )
    mcp = FastMCP("jellyfin-under-test")
    register_method_tools(mcp, UserClient, lambda: server, prefix="jellyfin")

    async def call(arguments: dict):
        async with Client(mcp) as client:
            return (
                await client.call_tool("jellyfin_find_user", arguments)
            ).structured_content

    # The name match folds case and carries the account state.
    found = asyncio.run(call({"name": "PERSON-ONE"}))
    assert found["found"] is True
    assert found["user_id"] == "user-1"
    assert found["name"] == "person-one"
    assert found["disabled"] is False
    assert found["administrator"] is False
    assert found["libraries"] == ["lib-music"]

    other = asyncio.run(call({"name": "person-two"}))
    assert other["user_id"] == "user-2"
    assert other["disabled"] is True
    assert other["all_libraries"] is True

    # No match says so; the read-only tool needs no approval.
    absent = asyncio.run(call({"name": "nobody-here"}))
    assert absent["found"] is False

    # The single sign-on link maps the external username to the user.
    linked = asyncio.run(call({"external_username": "person-two-idp"}))
    assert linked["found"] is True
    assert linked["user_id"] == "user-2"

    # A server without the plugin holds no links; the read is skipped.
    server.sso_configs = {}
    without = asyncio.run(call({"external_username": "person-two-idp"}))
    assert without["found"] is False

    # A lookup by email refuses and never guesses.
    with pytest.raises(RefusalError) as email:
        server.find_user(name="person-one@example.test")
    assert email.value.reason == "EMAIL_LOOKUP_UNSUPPORTED"

    # Several matches refuse rather than pick one.
    server.users.append(
        {
            "Id": "user-4",
            "Name": "Person-One",
            "Policy": {
                "IsAdministrator": False,
                "IsDisabled": False,
                "EnabledFolders": [],
                "EnableAllFolders": False,
            },
        }
    )
    with pytest.raises(RefusalError) as ambiguous:
        server.find_user(name="person-one")
    assert ambiguous.value.reason == "AMBIGUOUS_USER"
