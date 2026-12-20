# Generated User client
from collections.abc import Callable
from typing import Any

import requests
from scion_sdk.config import setting
from scion_sdk.exceptions import RefusalError
from scion_sdk.mcp.destructive import destructive_operation

from jellyfin_mcp.api.api_client_base import ApiBase
from jellyfin_mcp.api.api_client_sso import SsoClient
from jellyfin_mcp.api_views import AuthProviderListView, build_auth_provider_list_view
from jellyfin_mcp.connector_contracts import composite


def _default_libraries() -> list[str]:
    """The default library names the operator configures (CONN-JELLYFIN-MCP-R008).

    ``JELLYFIN_DEFAULT_LIBRARIES`` holds comma-separated library names; nothing
    configured means no library.
    """
    configured = setting("JELLYFIN_DEFAULT_LIBRARIES", "")
    return [item.strip() for item in str(configured or "").split(",") if item.strip()]


def _virtual_folder_ids(folders: Any) -> dict[str, str]:
    """The case-folded library name to folder id map of a virtual-folders read."""
    ids: dict[str, str] = {}
    for folder in (folders or {}).get("Items", []):
        name = str(folder.get("Name", "")).strip()
        folder_id = folder.get("ItemId")
        if name and folder_id is not None:
            ids[name.casefold()] = str(folder_id)
    return ids


def _least_privilege_policy(library_ids: list[str], disabled: bool) -> dict[str, Any]:
    """The non-administrator policy an ensured user holds (CONN-JELLYFIN-MCP-R008).

    No remote-control, media-deletion, download or user-management extras:
    user management needs the administrator flag, which stays off.
    """
    return {
        "IsAdministrator": False,
        "IsDisabled": disabled,
        "EnableAllFolders": False,
        "EnabledFolders": library_ids,
        "EnableAllDevices": False,
        "EnabledDevices": [],
        "EnableLiveTvAccess": False,
        "EnableLiveTvManagement": False,
        "EnableContentDeletion": False,
        "EnableContentDeletionFromFolders": [],
        "EnableContentDownloading": False,
        "EnablePublicSharing": False,
        "EnableRemoteControlOfOtherUsers": False,
        "EnableSharedDeviceControl": False,
        "EnableMediaPlayback": True,
        "EnableAudioPlaybackTranscoding": True,
        "MaxActiveSessions": 0,
    }


def _policy_matches(current: dict[str, Any], desired: dict[str, Any]) -> bool:
    """True when the held policy already is the desired one, list order aside."""
    for key, value in desired.items():
        held = current.get(key)
        if isinstance(value, list):
            if sorted(str(item) for item in held or []) != sorted(
                str(item) for item in value
            ):
                return False
        elif held != value:
            return False
    return True


def _admin_write(operation: Callable[..., Any], *args: Any) -> Any:
    """One administrator write, typed when the server answers 401 or 403."""
    try:
        return operation(*args)
    except requests.HTTPError as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        if status in (401, 403):
            raise RefusalError(
                "ADMIN_REFUSED", "the server refused the administrator operation"
            ) from exc
        raise


class UserClient(ApiBase):
    def get_devices(self, user_id: str | None = None) -> Any:
        """Get Devices."""
        endpoint = "/Devices"
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        return self.request("GET", endpoint, params=params)

    def delete_device(self, id: str | None = None) -> Any:
        """Deletes a device."""
        endpoint = "/Devices"
        params: dict[str, Any] = {}
        if id is not None:
            params["id"] = id
        return self.request("DELETE", endpoint, params=params)

    def get_device_info(self, id: str | None = None) -> Any:
        """Get info for a device."""
        endpoint = "/Devices/Info"
        params: dict[str, Any] = {}
        if id is not None:
            params["id"] = id
        return self.request("GET", endpoint, params=params)

    def get_device_options(self, id: str | None = None) -> Any:
        """Get options for a device."""
        endpoint = "/Devices/Options"
        params: dict[str, Any] = {}
        if id is not None:
            params["id"] = id
        return self.request("GET", endpoint, params=params)

    def update_device_options(
        self, id: str | None = None, body: dict[str, Any] | None = None
    ) -> Any:
        """Update device options."""
        endpoint = "/Devices/Options"
        params: dict[str, Any] = {}
        if id is not None:
            params["id"] = id
        return self.request("POST", endpoint, params=params, json_data=body)

    def post_user_image(
        self, user_id: str | None = None, body: dict[str, Any] | None = None
    ) -> Any:
        """Sets the user image."""
        endpoint = "/UserImage"
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        return self.request("POST", endpoint, params=params, json_data=body)

    def delete_user_image(self, user_id: str | None = None) -> Any:
        """Delete the user's image."""
        endpoint = "/UserImage"
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        return self.request("DELETE", endpoint, params=params)

    def get_user_image(
        self,
        user_id: str | None = None,
        tag: str | None = None,
        format: str | None = None,
    ) -> Any:
        """Get user profile image."""
        endpoint = "/UserImage"
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        if tag is not None:
            params["tag"] = tag
        if format is not None:
            params["format"] = format
        return self.request("GET", endpoint, params=params)

    def get_item_user_data(self, item_id: str, user_id: str | None = None) -> Any:
        """Get Item User Data."""
        endpoint = "/UserItems/{itemId}/UserData"
        endpoint = endpoint.replace("{itemId}", str(item_id))
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        return self.request("GET", endpoint, params=params)

    def update_item_user_data(
        self,
        item_id: str,
        user_id: str | None = None,
        body: dict[str, Any] | None = None,
    ) -> Any:
        """Update Item User Data."""
        endpoint = "/UserItems/{itemId}/UserData"
        endpoint = endpoint.replace("{itemId}", str(item_id))
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        return self.request("POST", endpoint, params=params, json_data=body)

    def authorize_quick_connect(
        self, code: str | None = None, user_id: str | None = None
    ) -> Any:
        """Authorizes a pending quick connect request."""
        endpoint = "/QuickConnect/Authorize"
        params: dict[str, Any] = {}
        if code is not None:
            params["code"] = code
        if user_id is not None:
            params["userId"] = user_id
        return self.request("POST", endpoint, params=params)

    def get_quick_connect_state(self, secret: str | None = None) -> Any:
        """Attempts to retrieve authentication information."""
        endpoint = "/QuickConnect/Connect"
        params: dict[str, Any] = {}
        if secret is not None:
            params["secret"] = secret
        return self.request("GET", endpoint, params=params)

    def get_quick_connect_enabled(self) -> Any:
        """Gets the current quick connect state."""
        endpoint = "/QuickConnect/Enabled"
        params = None
        return self.request("GET", endpoint, params=params)

    def initiate_quick_connect(self) -> Any:
        """Initiate a new quick connect request."""
        endpoint = "/QuickConnect/Initiate"
        params = None
        return self.request("POST", endpoint, params=params)

    # The effect-check write-token rule serves this read only with a
    # destructive declaration (the tool name carries "reset"), and the
    # endpoint's response shape is defined by an external openapi
    # document, not the Jellyfin core source, so no field model would be
    # honest; the declaration is the treatment the task sanctions.
    @destructive_operation
    def _get_password_reset_providers(self) -> Any:
        """Get all password reset providers, served destructive."""
        endpoint = "/Auth/PasswordResetProviders"
        params = None
        return self.request("GET", endpoint, params=params)

    def _get_auth_providers(self) -> AuthProviderListView:
        """Get all auth providers, each with the name and id the endpoint serves.

        The endpoint serves fixed NameIdPair rows (CONN-JELLYFIN-MCP-R013):
        the closed view picks the row's real fixed non-secret fields, so
        nothing the endpoint serves is dropped and no free-form field can
        enter the served shape.
        """
        endpoint = "/Auth/Providers"
        params = None
        return build_auth_provider_list_view(
            self.request("GET", endpoint, params=params)
        )

    def get_sessions(
        self,
        controllable_by_user_id: str | None = None,
        device_id: str | None = None,
        active_within_seconds: int | None = None,
    ) -> Any:
        """Gets a list of sessions."""
        endpoint = "/Sessions"
        params: dict[str, Any] = {}
        if controllable_by_user_id is not None:
            params["controllableByUserId"] = controllable_by_user_id
        if device_id is not None:
            params["deviceId"] = device_id
        if active_within_seconds is not None:
            params["activeWithinSeconds"] = active_within_seconds
        return self.request("GET", endpoint, params=params)

    def send_full_general_command(
        self, session_id: str, body: dict[str, Any] | None = None
    ) -> Any:
        """Issues a full general command to a client."""
        endpoint = "/Sessions/{sessionId}/Command"
        endpoint = endpoint.replace("{sessionId}", str(session_id))
        params = None
        return self.request("POST", endpoint, params=params, json_data=body)

    def send_general_command(self, session_id: str, command: str) -> Any:
        """Issues a general command to a client."""
        endpoint = "/Sessions/{sessionId}/Command/{command}"
        endpoint = endpoint.replace("{sessionId}", str(session_id))
        endpoint = endpoint.replace("{command}", str(command))
        params = None
        return self.request("POST", endpoint, params=params)

    def send_message_command(
        self, session_id: str, body: dict[str, Any] | None = None
    ) -> Any:
        """Issues a command to a client to display a message to the user."""
        endpoint = "/Sessions/{sessionId}/Message"
        endpoint = endpoint.replace("{sessionId}", str(session_id))
        params = None
        return self.request("POST", endpoint, params=params, json_data=body)

    def add_user_to_session(self, session_id: str, user_id: str) -> Any:
        """Adds an additional user to a session."""
        endpoint = "/Sessions/{sessionId}/User/{userId}"
        endpoint = endpoint.replace("{sessionId}", str(session_id))
        endpoint = endpoint.replace("{userId}", str(user_id))
        params = None
        return self.request("POST", endpoint, params=params)

    def remove_user_from_session(self, session_id: str, user_id: str) -> Any:
        """Removes an additional user from a session."""
        endpoint = "/Sessions/{sessionId}/User/{userId}"
        endpoint = endpoint.replace("{sessionId}", str(session_id))
        endpoint = endpoint.replace("{userId}", str(user_id))
        params = None
        return self.request("DELETE", endpoint, params=params)

    def post_capabilities(
        self,
        id: str | None = None,
        playable_media_types: list[Any] | None = None,
        supported_commands: list[Any] | None = None,
        supports_media_control: bool | None = None,
        supports_persistent_identifier: bool | None = None,
    ) -> Any:
        """Updates capabilities for a device."""
        endpoint = "/Sessions/Capabilities"
        params: dict[str, Any] = {}
        if id is not None:
            params["id"] = id
        if playable_media_types is not None:
            params["playableMediaTypes"] = playable_media_types
        if supported_commands is not None:
            params["supportedCommands"] = supported_commands
        if supports_media_control is not None:
            params["supportsMediaControl"] = supports_media_control
        if supports_persistent_identifier is not None:
            params["supportsPersistentIdentifier"] = supports_persistent_identifier
        return self.request("POST", endpoint, params=params)

    def post_full_capabilities(
        self, id: str | None = None, body: dict[str, Any] | None = None
    ) -> Any:
        """Updates capabilities for a device."""
        endpoint = "/Sessions/Capabilities/Full"
        params: dict[str, Any] = {}
        if id is not None:
            params["id"] = id
        return self.request("POST", endpoint, params=params, json_data=body)

    def report_session_ended(self) -> Any:
        """Reports that a session has ended."""
        endpoint = "/Sessions/Logout"
        params = None
        return self.request("POST", endpoint, params=params)

    def report_viewing(
        self, session_id: str | None = None, item_id: str | None = None
    ) -> Any:
        """Reports that a session is viewing an item."""
        endpoint = "/Sessions/Viewing"
        params: dict[str, Any] = {}
        if session_id is not None:
            params["sessionId"] = session_id
        if item_id is not None:
            params["itemId"] = item_id
        return self.request("POST", endpoint, params=params)

    def get_first_user_2(self) -> Any:
        """Gets the first user."""
        endpoint = "/Startup/FirstUser"
        params = None
        return self.request("GET", endpoint, params=params)

    def get_first_user(self) -> Any:
        """Gets the first user."""
        endpoint = "/Startup/User"
        params = None
        return self.request("GET", endpoint, params=params)

    def update_startup_user(self, body: dict[str, Any] | None = None) -> Any:
        """Sets the user name and password."""
        endpoint = "/Startup/User"
        params = None
        return self.request("POST", endpoint, params=params, json_data=body)

    def get_users(
        self, is_hidden: bool | None = None, is_disabled: bool | None = None
    ) -> Any:
        """Gets a list of users."""
        endpoint = "/Users"
        params: dict[str, Any] = {}
        if is_hidden is not None:
            params["isHidden"] = is_hidden
        if is_disabled is not None:
            params["isDisabled"] = is_disabled
        return self.request("GET", endpoint, params=params)

    def update_user(
        self, user_id: str | None = None, body: dict[str, Any] | None = None
    ) -> Any:
        """Updates a user."""
        endpoint = "/Users"
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        return self.request("POST", endpoint, params=params, json_data=body)

    def get_user_by_id(self, user_id: str) -> Any:
        """Gets a user by Id."""
        endpoint = "/Users/{userId}"
        endpoint = endpoint.replace("{userId}", str(user_id))
        params = None
        return self.request("GET", endpoint, params=params)

    def delete_user(self, user_id: str) -> Any:
        """Deletes a user."""
        endpoint = "/Users/{userId}"
        endpoint = endpoint.replace("{userId}", str(user_id))
        params = None
        return self.request("DELETE", endpoint, params=params)

    def update_user_policy(
        self, user_id: str, body: dict[str, Any] | None = None
    ) -> Any:
        """Updates a user policy."""
        endpoint = "/Users/{userId}/Policy"
        endpoint = endpoint.replace("{userId}", str(user_id))
        params = None
        return self.request("POST", endpoint, params=params, json_data=body)

    def authenticate_user_by_name(self, body: dict[str, Any] | None = None) -> Any:
        """Authenticates a user by name."""
        endpoint = "/Users/AuthenticateByName"
        params = None
        return self.request("POST", endpoint, params=params, json_data=body)

    def authenticate_with_quick_connect(
        self, body: dict[str, Any] | None = None
    ) -> Any:
        """Authenticates a user with quick connect."""
        endpoint = "/Users/AuthenticateWithQuickConnect"
        params = None
        return self.request("POST", endpoint, params=params, json_data=body)

    def forgot_password(self, body: dict[str, Any] | None = None) -> Any:
        """Initiates the forgot password process for a local user."""
        endpoint = "/Users/ForgotPassword"
        params = None
        return self.request("POST", endpoint, params=params, json_data=body)

    def forgot_password_pin(self, body: dict[str, Any] | None = None) -> Any:
        """Redeems a forgot password pin."""
        endpoint = "/Users/ForgotPassword/Pin"
        params = None
        return self.request("POST", endpoint, params=params, json_data=body)

    def get_current_user(self) -> Any:
        """Gets the user based on auth token."""
        endpoint = "/Users/Me"
        params = None
        return self.request("GET", endpoint, params=params)

    def create_user_by_name(self, body: dict[str, Any] | None = None) -> Any:
        """Creates a user."""
        endpoint = "/Users/New"
        params = None
        return self.request("POST", endpoint, params=params, json_data=body)

    def update_user_password(
        self, user_id: str | None = None, body: dict[str, Any] | None = None
    ) -> Any:
        """Updates a user's password."""
        endpoint = "/Users/Password"
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        return self.request("POST", endpoint, params=params, json_data=body)

    def get_public_users(self) -> Any:
        """Gets a list of publicly visible users for display on a login screen."""
        endpoint = "/Users/Public"
        params = None
        return self.request("GET", endpoint, params=params)

    def delete_user_item_rating(self, item_id: str, user_id: str | None = None) -> Any:
        """Deletes a user's saved personal rating for an item."""
        endpoint = "/UserItems/{itemId}/Rating"
        endpoint = endpoint.replace("{itemId}", str(item_id))
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        return self.request("DELETE", endpoint, params=params)

    def update_user_item_rating(
        self, item_id: str, user_id: str | None = None, likes: bool | None = None
    ) -> Any:
        """Updates a user's rating for an item."""
        endpoint = "/UserItems/{itemId}/Rating"
        endpoint = endpoint.replace("{itemId}", str(item_id))
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        if likes is not None:
            params["likes"] = likes
        return self.request("POST", endpoint, params=params)

    def get_user_views(
        self,
        user_id: str | None = None,
        include_external_content: bool | None = None,
        preset_views: list[Any] | None = None,
        include_hidden: bool | None = None,
    ) -> Any:
        """Get user views."""
        endpoint = "/UserViews"
        params: dict[str, Any] = {}
        if user_id is not None:
            params["userId"] = user_id
        if include_external_content is not None:
            params["includeExternalContent"] = include_external_content
        if preset_views is not None:
            params["presetViews"] = preset_views
        if include_hidden is not None:
            params["includeHidden"] = include_hidden
        return self.request("GET", endpoint, params=params)

    @composite
    # Row: CONN-JELLYFIN-MCP-R008 — declared destructive: the effect is the
    # owner-approval gate until scion-sdk 0.18.1 replaces it with
    # approval_required.
    @destructive_operation
    def ensure_user(
        self,
        name: str,
        libraries: list[str] | None = None,
        disabled: bool = False,
    ) -> dict[str, Any]:
        """Ensures the user exists with a least-privilege non-administrator policy.

        Creates the user when absent and otherwise reads it, then sets the
        policy to a non-administrator with access to exactly the named
        libraries, resolved through the virtual folders. No library name means
        the default set the operator configures in JELLYFIN_DEFAULT_LIBRARIES,
        and none configured means no library. It generates no password and
        sets none: the account is for single sign-on or a reset the operator
        sends, and a local password is set only through jellyfin_update_user_password.
        A second call with the same arguments changes nothing and says so. The
        disabled flag sets IsDisabled, and a later call without it enables the
        user again.
        """
        name = name.strip()
        if not name:
            raise RefusalError("USER_NAME_INVALID", "the user name is empty")
        wanted = (
            [str(item).strip() for item in libraries if str(item).strip()]
            if libraries is not None
            else _default_libraries()
        )
        folder_ids = _virtual_folder_ids(self.get_virtual_folders())
        library_ids = []
        for library in wanted:
            folder_id = folder_ids.get(library.casefold())
            if folder_id is None:
                raise RefusalError(
                    "LIBRARY_UNKNOWN", f"the server holds no library named {library}"
                )
            library_ids.append(folder_id)
        users = self.get_users()
        existing = next(
            (
                user
                for user in users
                if str(user.get("Name", "")).casefold() == name.casefold()
            ),
            None,
        )
        if existing is not None and (existing.get("Policy") or {}).get(
            "IsAdministrator"
        ):
            raise RefusalError(
                "USER_EXISTS_ADMIN",
                f"the user {name} exists as an administrator and is never changed",
            )
        created = existing is None
        if created:
            existing = _admin_write(self.create_user_by_name, {"Name": name})
        user_id = str(existing.get("Id", ""))
        policy = _least_privilege_policy(library_ids, disabled)
        changed = not _policy_matches(existing.get("Policy") or {}, policy)
        if changed:
            _admin_write(self.update_user_policy, user_id, policy)
        if created:
            message = (
                "created the user and set the requested policy"
                if changed
                else "created the user"
            )
        elif changed:
            message = "the user existed; the policy now holds the requested state"
        else:
            message = "the user already held the requested state; nothing changed"
        return {
            "user_id": user_id,
            "name": str(existing.get("Name", name)),
            "created": created,
            "changed": changed,
            "disabled": disabled,
            "libraries": wanted,
            "message": message,
        }

    @composite
    def find_user(
        self, name: str | None = None, external_username: str | None = None
    ) -> dict[str, Any]:
        """Find the one user by name or by single sign-on link, read-only.

        The name match folds case. The link match reads the single sign-on
        plugin's canonical links — the link read of row R010 — and returns
        the user they map the external username to; a server without the
        plugin simply holds no links. The server holds no email address for
        a user, so a lookup by email refuses and never guesses. Several
        matches refuse rather than pick one; no match says so. The name
        takes precedence when both are named.
        """
        users = self.get_users()
        if name is not None:
            needle = name.strip().casefold()
            if "@" in needle:
                raise RefusalError(
                    "EMAIL_LOOKUP_UNSUPPORTED",
                    "the server holds no email address for a user",
                )
            if not needle:
                raise RefusalError("USER_NAME_INVALID", "the user name is empty")
            matched = [
                user for user in users if str(user.get("Name", "")).casefold() == needle
            ]
        elif external_username is not None:
            external_username = external_username.strip()
            if not external_username:
                raise RefusalError("INVALID_ARGUMENT", "the external username is empty")
            held = self._sso_link_users(external_username)
            matched = [user for user in users if str(user.get("Id", "")) in held]
        else:
            raise RefusalError(
                "INVALID_ARGUMENT",
                "the lookup names neither a user name nor an external username",
            )
        if len(matched) > 1:
            raise RefusalError("AMBIGUOUS_USER", "several users match the lookup")
        if not matched:
            return {
                "found": False,
                "user_id": None,
                "name": None,
                "disabled": None,
                "administrator": None,
                "libraries": [],
                "all_libraries": False,
                "message": "the server holds no user matching the lookup",
            }
        user = matched[0]
        policy = user.get("Policy") or {}
        return {
            "found": True,
            "user_id": str(user.get("Id", "")),
            "name": str(user.get("Name", "")),
            "disabled": bool(policy.get("IsDisabled", False)),
            "administrator": bool(policy.get("IsAdministrator", False)),
            "libraries": [str(folder) for folder in policy.get("EnabledFolders") or []],
            "all_libraries": bool(policy.get("EnableAllFolders", False)),
            "message": "the user holds an account",
        }

    def _sso_link_users(self, external_username: str) -> set[str]:
        """The user ids the single sign-on plugin links the name to (row R010).

        A server without the plugin answers 404 and simply holds no links;
        the read is skipped rather than refused.
        """
        try:
            configs = SsoClient(self)._get_sso_providers()
        except RefusalError as exc:
            if exc.reason == "SSO_PLUGIN_ABSENT":
                return set()
            raise
        held: set[str] = set()
        for view in configs.providers.values():
            for name, user_id in view.canonical_links.items():
                if name == external_username:
                    held.add(user_id)
        return held
