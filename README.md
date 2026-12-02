# Menu API

A tiny café menu API for testing `cube app import`. Python standard library only, read-only data in memory.

| Request | Answer |
|---|---|
| `GET /health` | `{"status": "ok"}` (always at the root) |
| `GET <BASE_PATH>/` | an HTML page listing the menu |
| `GET <BASE_PATH>/menu` | the menu as JSON |
| `GET <BASE_PATH>/menu/<id>` | one item, or 404 |

Run: `PORT=8080 BASE_PATH=/menu-test python3 -m app` · Test: `python3 -m unittest discover -s tests -v`
