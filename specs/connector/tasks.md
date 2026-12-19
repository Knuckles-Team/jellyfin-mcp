# CONN-JELLYFIN-MCP — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T002 [US1] CONN-JELLYFIN-MCP-R001 MediaBrowser token header.
- [x] T001 [US1] CONN-JELLYFIN-MCP-R002 Env declarations match the code.
- [x] T003 [US1] CONN-JELLYFIN-MCP-R003 One typed tool per operation; condensed action tools removed.
- [x] T004 [US1] CONN-JELLYFIN-MCP-R004 Item read works without a user.
- [x] T005 [US1] CONN-JELLYFIN-MCP-R005 The whole surface is declared.
- [x] T006 [US1] CONN-JELLYFIN-MCP-R006 Serve the scion-sdk 0.17 line: move the pin, relock, and bind the test.
- [x] T007 [US1] CONN-JELLYFIN-MCP-R007 Declare the peer edge of the media-library-link contract on the library source and bind the test.
- [x] T008 [US2] CONN-JELLYFIN-MCP-R003.1 Composite tools are typed and declared, never routed.
- [x] T009 [US2] CONN-JELLYFIN-MCP-R008 Ensure a user exists with least privilege.
- [x] T010 [US2] CONN-JELLYFIN-MCP-R009 Find a user by name or by external link.
- [x] T011 [US2] CONN-JELLYFIN-MCP-R010 Single sign-on canonical links and provider config, secret never returned.
- [x] T012 [US2] CONN-JELLYFIN-MCP-R011 Match a wanted song list against the audio library.
- [x] T013 [US2] CONN-JELLYFIN-MCP-R012 Reconcile an ordered playlist, idempotently.
- [ ] T014 [US1] CONN-JELLYFIN-MCP-R013 Serve the credential-capable reads destructive with real content or closed fixed-field views, and bind the tests.
