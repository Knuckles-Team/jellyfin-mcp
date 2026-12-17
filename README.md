# Jellyfin

[Pages](https://knuckles-team.github.io/jellyfin-mcp/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=jellyfin-mcp) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/jellyfin-mcp)](https://pypi.org/project/jellyfin-mcp/) [![License](https://img.shields.io/pypi/l/jellyfin-mcp)](LICENSE) [![CI](https://github.com/Knuckles-Team/jellyfin-mcp/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/jellyfin-mcp/actions/workflows/connector.yml)

Browse and manage a Jellyfin media server: your library, users, playback sessions, live TV, plugins and server settings.

## What you can ask

- What movies were added to my library this week, and which episodes are next up for me?
- Who is watching something on my server right now, and on which device?
- Find missing subtitles for this episode and download the English ones.

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Jellyfin tools")`. Arbora serves this connector as the fleet server `jellyfin-mcp`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `jellyfin-mcp`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install jellyfin-mcp
JELLYFIN_URL=https://jellyfin.example.com JELLYFIN_API_KEY=your-api-key jellyfin-mcp --transport stdio
```

## Example

Returns the server name, version and address; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "jellyfin-mcp",
        "tool": "jellyfin_get_public_system_info",
        "arguments": {},
    },
)
```

## Tools by purpose

370 tools; 204 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Instant mixes | Build an instant playlist from an album, artist, song, genre, playlist or item. | none |
| SyncPlay | Create, join and control group watch sessions that play in sync. | `jellyfin_sync_play_buffering`, `jellyfin_sync_play_create_group`, `jellyfin_sync_play_join_group`, `jellyfin_sync_play_leave_group`, `jellyfin_sync_play_move_playlist_item`, `jellyfin_sync_play_next_item`, `jellyfin_sync_play_pause`, `jellyfin_sync_play_ping`, `jellyfin_sync_play_previous_item`, `jellyfin_sync_play_queue`, `jellyfin_sync_play_ready`, `jellyfin_sync_play_remove_from_playlist`, `jellyfin_sync_play_seek`, `jellyfin_sync_play_set_ignore_wait`, `jellyfin_sync_play_set_new_queue`, `jellyfin_sync_play_set_playlist_item`, `jellyfin_sync_play_set_repeat_mode`, `jellyfin_sync_play_set_shuffle_mode`, `jellyfin_sync_play_stop`, `jellyfin_sync_play_unpause` |
| Subtitles and lyrics | Find, download, upload, read and delete subtitles and lyrics, and fetch fallback fonts. | `jellyfin_delete_lyrics`, `jellyfin_delete_subtitle`, `jellyfin_download_remote_lyrics`, `jellyfin_download_remote_subtitles`, `jellyfin_upload_lyrics`, `jellyfin_upload_subtitle` |
| Images | Read, set, delete and download item, person, genre, studio, user and plugin images. | `jellyfin_delete_item_image`, `jellyfin_delete_item_image_by_index`, `jellyfin_delete_user_image`, `jellyfin_download_remote_image`, `jellyfin_post_user_image`, `jellyfin_set_item_image`, `jellyfin_set_item_image_by_index`, `jellyfin_update_item_image_index` |
| Streaming | Open audio, video and live streams, including HLS playlists and segments, and read playback and bitrate information. | `jellyfin_close_live_stream`, `jellyfin_get_posted_playback_info`, `jellyfin_open_live_stream`, `jellyfin_stop_encoding_process` |
| Playback reporting and ratings | Report that playback started, progressed or stopped, and mark items played, favourite or rated. | `jellyfin_delete_user_item_rating`, `jellyfin_mark_favorite_item`, `jellyfin_mark_played_item`, `jellyfin_mark_unplayed_item`, `jellyfin_on_playback_progress`, `jellyfin_on_playback_start`, `jellyfin_on_playback_stopped`, `jellyfin_ping_playback_session`, `jellyfin_report_playback_progress`, `jellyfin_report_playback_start`, `jellyfin_report_playback_stopped`, `jellyfin_report_session_ended`, `jellyfin_report_viewing`, `jellyfin_unmark_favorite_item`, `jellyfin_update_item_user_data`, `jellyfin_update_user_item_rating` |
| Playlists and collections | Create, read, change and fill playlists and collections and share a playlist with users. | `jellyfin_add_item_to_playlist`, `jellyfin_add_to_collection`, `jellyfin_create_collection`, `jellyfin_create_playlist`, `jellyfin_remove_from_collection`, `jellyfin_remove_item_from_playlist`, `jellyfin_remove_user_from_playlist`, `jellyfin_update_playlist`, `jellyfin_update_playlist_user` |
| Sessions and remote control | See active sessions and send play, pause, message and other commands to a client. | `jellyfin_add_user_to_session`, `jellyfin_display_content`, `jellyfin_play`, `jellyfin_post_capabilities`, `jellyfin_post_full_capabilities`, `jellyfin_remove_user_from_session`, `jellyfin_send_full_general_command`, `jellyfin_send_general_command`, `jellyfin_send_message_command`, `jellyfin_send_playstate_command`, `jellyfin_send_system_command` |
| Plugins and packages | Install, enable, disable, configure and remove plugins and packages, and manage package repositories. | `jellyfin_cancel_package_installation`, `jellyfin_disable_plugin`, `jellyfin_enable_plugin`, `jellyfin_get_plugin_manifest`, `jellyfin_install_package`, `jellyfin_set_repositories`, `jellyfin_uninstall_plugin`, `jellyfin_uninstall_plugin_by_version`, `jellyfin_update_plugin_configuration` |
| Scheduled tasks | List, start, stop and change the server's scheduled tasks. | `jellyfin_start_task`, `jellyfin_stop_task`, `jellyfin_update_task` |
| Backups | Create, list and restore server backups. | `jellyfin_create_backup`, `jellyfin_start_restore_backup` |
| Branding and splash screen | Read and change the login page branding and the custom splash screen. | `jellyfin_delete_custom_splashscreen`, `jellyfin_update_branding_configuration`, `jellyfin_upload_custom_splashscreen` |
| Tuners and listing providers | Add and remove tuner hosts and guide listing providers and discover tuners. | `jellyfin_add_listing_provider`, `jellyfin_add_tuner_host`, `jellyfin_delete_listing_provider`, `jellyfin_delete_tuner_host`, `jellyfin_reset_tuner` |
| Recordings and timers | List, play and delete recordings and create, change and cancel timers and series timers. | `jellyfin_cancel_series_timer`, `jellyfin_cancel_timer`, `jellyfin_create_series_timer`, `jellyfin_create_timer`, `jellyfin_delete_recording`, `jellyfin_update_series_timer`, `jellyfin_update_timer` |
| Live TV | Browse live TV channels, programs and the guide. | `jellyfin_get_programs`, `jellyfin_set_channel_mapping` |
| API keys and quick connect | Create, list and revoke API keys and run the quick connect sign-in. | `jellyfin_authenticate_with_quick_connect`, `jellyfin_authorize_quick_connect`, `jellyfin_create_key`, `jellyfin_initiate_quick_connect`, `jellyfin_revoke_key` |
| Users and sign-in | List, create, change and delete users and their policies and passwords, and sign users in. | `jellyfin_authenticate_user_by_name`, `jellyfin_create_user_by_name`, `jellyfin_delete_user`, `jellyfin_forgot_password`, `jellyfin_forgot_password_pin`, `jellyfin_update_display_preferences`, `jellyfin_update_startup_user`, `jellyfin_update_user`, `jellyfin_update_user_configuration`, `jellyfin_update_user_password`, `jellyfin_update_user_policy` |
| Devices | List and configure devices that have connected, and remove them. | `jellyfin_delete_device`, `jellyfin_update_device_options` |
| Libraries and folders | Add, rename and remove libraries, their media paths and library options. | `jellyfin_add_media_path`, `jellyfin_add_virtual_folder`, `jellyfin_refresh_library`, `jellyfin_remove_media_path`, `jellyfin_remove_virtual_folder`, `jellyfin_rename_virtual_folder`, `jellyfin_update_library_options`, `jellyfin_update_media_path` |
| Server information | Read server details, storage, time and ping, and the supported countries, cultures and ratings. | `jellyfin_post_ping_system` |
| Server settings and maintenance | Read and change server configuration, browse server paths, read logs, run first-time setup, and restart or shut the server down. | `jellyfin_complete_wizard`, `jellyfin_log_file`, `jellyfin_restart_application`, `jellyfin_set_remote_access`, `jellyfin_shutdown_application`, `jellyfin_update_configuration`, `jellyfin_update_initial_configuration`, `jellyfin_update_named_configuration`, `jellyfin_validate_path` |
| Item editing and metadata search | Edit item details, search online sources for matches, merge versions, move and delete items. | `jellyfin_apply_search_criteria`, `jellyfin_delete_alternate_sources`, `jellyfin_delete_item`, `jellyfin_delete_items`, `jellyfin_get_book_remote_search_results`, `jellyfin_get_box_set_remote_search_results`, `jellyfin_get_movie_remote_search_results`, `jellyfin_get_music_album_remote_search_results`, `jellyfin_get_music_artist_remote_search_results`, `jellyfin_get_music_video_remote_search_results`, `jellyfin_get_person_remote_search_results`, `jellyfin_get_series_remote_search_results`, `jellyfin_get_trailer_remote_search_results`, `jellyfin_merge_versions`, `jellyfin_move_item`, `jellyfin_refresh_item`, `jellyfin_update_item`, `jellyfin_update_item_content_type` |
| Tell Jellyfin about new media | Tell Jellyfin that movies, series or other media were added or changed by an outside tool. | `jellyfin_post_added_movies`, `jellyfin_post_added_series`, `jellyfin_post_updated_media`, `jellyfin_post_updated_movies`, `jellyfin_post_updated_series` |
| Knowledge graph | Load the Jellyfin library and its posters into the knowledge graph. | `jellyfin_ingest_library`, `jellyfin_ingest_posters` |
| Browse the library | Search and browse items, episodes, people, genres, studios, recommendations, resume and next-up lists. | none |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `JELLYFIN_URL` | yes | The address of your Jellyfin server. |
| `JELLYFIN_API_KEY` | yes | An API key created in the Jellyfin dashboard. |
| `JELLYFIN_USERNAME` | no | User name, to sign in as a user instead of with an API key. |
| `JELLYFIN_PASSWORD` | no | Password for that user. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
