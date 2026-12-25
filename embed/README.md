# ains-project-mate-embed

**[Project Mate](https://dev-projectmate.ai-no-te.io/tracker) is a hosted task queue and board for apps that run agents.** There is nothing to host: agents claim the next task over REST, SDKs or MCP, no two get the same one, tasks can wait for other tasks, a person can approve finished work, and your customers watch the board inside your product. No seat fees: US$1 per 1,000 writes, US$0.05 per 1,000 reads and US$5 per 1,000 board sessions, with a free test key. [Agent guide](https://projects.ai-no-te.io/llms.txt) · [Pricing](https://dev-projectmate.ai-no-te.io/docs/tracker/pricing) · [Status](https://dev-projectmate.ai-no-te.io/docs/tracker/status)

Put a board (or a list, one item, a dependency map, the active sessions) inside your product. We host the views; you add one server route and a few lines in the page.

```
npm install ains-project-mate-embed
```

```
your page ──getAuthToken()──▶ your server ──POST /tracker/v1/embed/tokens (API key)──▶ our API
   │                                                                                    │
   └── frame (hosted by us) ◀──── single-use token, 2 minutes ◀─────────────────────────┘
```

## 1. Allow your page's origin (console, once)

Console → Project Mate → Embed → add every origin that will show the embed, exactly as `https://app.example.com`
(scheme and host, no path, no wildcard; at most 10). Sandbox accounts may also use `http://localhost:<port>`.
An origin that is not listed cannot frame the embed, and cannot get a token. The console shows your **embed id** (`e` + 16 hex); it is also `embed_id` in the answer when your server mints a token.

This step and creating the key are for a person: they sign in at <https://dev-projectmate.ai-no-te.io/origins/>. Everything below can be done by a coding agent.

## 2. Mint tokens on YOUR server (never in the browser)

The API key stays on your server. The token is single use and lives two minutes; it is bound to your page's origin.

```js
// Node 18+, any framework. AINS_API_KEY comes from your secret store.
import express from "express";
const app = express();

app.post("/tracker-token", requireLoggedInUser, async (req, res) => {
  const r = await fetch("https://projects.ai-no-te.io/tracker/v1/embed/tokens", {
    method: "POST",
    headers: {
      authorization: `Bearer ${process.env.AINS_API_KEY}`,
      "content-type": "application/json",
      "ains-workspace": "default",            // the workspace this person sees; any name, made on the first write
    },
    body: JSON.stringify({
      origin: "https://app.example.com",      // your page's origin, must be on the allow-list
      actor: req.user.id,                     // who is looking; shows up as the actor on changes
      actor_kind: "person",
      read_only: !req.user.canEdit,           // true: this person can look, not change
      scopes: ["items:create", "items:status", "comments:create"], // optional capability scopes
      project_ids: ["CLIENT"],                // optional project allowlist
      ttl_seconds: 120,                       // 30 to 600
    }),
  });
  if (!r.ok) return res.status(502).json({ error: "mint_failed" });
  const { token } = await r.json();
  res.set("cache-control", "no-store").json({ token });
});
```

- **Address:** `https://projects.ai-no-te.io` is both the API's address and `host` below, for test and live keys.
- **Plan:** test keys can embed on every plan. Live keys need the App plan; without it the answer is `403` with detail `plan_no_embed`.
- **Workspace:** a name that has never been used is not an error; the board opens empty. If a board is empty when it should not be, compare this name with the one your agents write to.
- **Without `scopes` and without `read_only`** the viewer can change everything: create, edit, move and delete items, comment, take items over, create projects. The active sessions view always needs the scope `sessions:read`.
- **Without `project_ids`** the viewer sees every project in the workspace.

A token is for one page load: call your route each time (the SDK does, see below). Do not cache or log tokens.

## 3. Show the board

The frame fills its element, so give the element a height (`<div id="board" style="height: 640px"></div>`), set `frameParams.height`, or use `autoHeight: true`. Without one the board is a strip about 150 pixels high.

```js
import { init, BoardEmbed, EmbedEvent, HostEvent, Action, AuthStatus } from "ains-project-mate-embed";

init({
  host: "https://projects.ai-no-te.io",
  embedId: "e0123456789abcdef",
  getAuthToken: () => fetch("/tracker-token", { method: "POST" }).then((r) => r.json()).then((j) => j.token),
  customizations: {
    style: { variables: { accent: "#0b5fff", radius: "8px" } },
    content: { strings: { "status.backlog": "To do" } },
  },
}).on(AuthStatus.Failure, (why) => console.warn("board sign-in failed:", why));

const board = new BoardEmbed("#board", { hiddenActions: [Action.Remove], frameParams: { height: 640 } });
board.on(EmbedEvent.ItemSelect, ({ id }) => console.log("selected", id));
board.render();

await board.trigger(HostEvent.Navigate, { view: "list" });
```

**React** (18 or later): call `init` once outside your components, then

```jsx
import { BoardEmbed, useEmbedRef } from "ains-project-mate-embed/react";

function Work() {
  const board = useEmbedRef();
  return <BoardEmbed ref={board} style={{ height: 640 }} onItemSelect={({ id }) => board.current.trigger("navigate", { view: "item", item_id: id })} />;
}
```

A changed look, wording, language, filter or list of hidden actions is sent to the open board. Other changed props open a new one.

**No bundler:** either file works, from your own server or a public copy of the package:

```html
<!-- names on window.TrackerEmbed -->
<script src="https://cdn.jsdelivr.net/npm/ains-project-mate-embed@1.0.0/dist/tracker-embed.min.js"></script>

<!-- or as a module -->
<script type="module">
  import { init, BoardEmbed } from "https://cdn.jsdelivr.net/npm/ains-project-mate-embed@1.0.0/dist/tracker-embed.esm.js";
</script>
```

## Reference

### `init(config)`

Once per page, before any board.

| Field | |
|---|---|
| `host` | where the board is served from; https (http only for localhost) |
| `embedId` | from the console |
| `getAuthToken` | returns a promise of a fresh token from your server |
| `autoLogin` | renew the session by itself (default `true`) |
| `customizations` | look and wording of every board on the page |
| `locale` | `"en"` or `"ja"` |

It returns an emitter for the sign-in status: `.on(AuthStatus.Success \| Failure \| Expired \| Logout, callback)`.

`logout()` clears every open board and asks for no more tokens: call it when your user signs out. `login()` signs the boards in again. With `autoLogin: false` you get `AuthStatus.Expired` before a session ends, and `login()` renews it.

### Boards

`new BoardEmbed(el, config?)`, `ListEmbed`, `MapEmbed`, `SessionsEmbed`, and `ItemEmbed(el, { itemId })`. `el` is an element or a selector.

| Method | |
|---|---|
| `render()` | puts it on the page |
| `on(event, callback)` / `off(event, callback)` | events; the callback gets `(payload, name)` |
| `trigger(command, payload?)` | a promise: `true` when the board has taken the command, `false` when it was not valid or not taken within 10 seconds |
| `destroy()` | removes it |

| Config | |
|---|---|
| `hiddenActions` | actions to hide |
| `visibleActions` | show only these actions |
| `filter`, `projectId` | what to show |
| `customizations`, `locale` | on top of the ones given to `init` |
| `frameParams` | `{ width, height }`; a number is pixels |
| `autoHeight` | grow with the content |
| `title` | the frame's name for screen readers (default "Board") |

### Events: `EmbedEvent`

| Name | Value | Payload |
|---|---|---|
| `Init` | `init` | the frame was added |
| `AuthInit` | `authenticated` | `{ expires_at }` |
| `Load` | `loaded` | `{ view }`: the data is on screen |
| `ItemSelect` | `item_selected` | `{ id }` |
| `ItemChange` | `item_changed` | `{ id, action, version? }` |
| `Resize` | `resize` | `{ height }` in pixels |
| `AuthExpire` | `auth_expired` | only with `autoLogin: false` |
| `Error` | `error` | `{ code, detail? }` |
| `All` | `*` | every event |

### Commands: `HostEvent`

| Name | Value | Payload |
|---|---|---|
| `Navigate` | `navigate` | `{ view, item_id?, project_id? }` |
| `Filter` | `filter` | `{ status?, priority?, tag?, assignee?, q?, project_id? }`; empty clears it |
| `Refresh` | `refresh` | none |
| `SetTheme` | `theme` | any look values |
| `SetLocale` | `locale` | `{ locale }` |
| `SetHiddenActions` | `actions` | `{ hidden?, visible? }` |
| `SetStrings` | `strings` | your wording; replaces what was set before |

Commands sent before the board is ready wait and go out in order.

### Actions: `Action`

`create_item`, `create_project`, `move`, `edit`, `assign`, `take_over`, `comment`, `remove`, `end_session`, `filter`.

**Hiding an action changes the look only.** What a person may do is set by the token: use `read_only` and `scopes` when your server asks for it.

### Wording

`customizations.content.strings` replaces our words with yours. A value is the text, or `{ text, tip }`. Names are `status.*` (`backlog`, `in_progress`, `waiting`, `in_review`, `done`), `priority.*` (`urgent`, `high`, `medium`, `low`), `owner.*` (`agent`, `person`) and `ui.*` (such as `ui.add`, `ui.newItem`, `ui.search`, `ui.remove`, `ui.comment`, `ui.release`). Up to 100 entries of up to 120 characters; unknown names are ignored.

### Look

Only these; anything else is dropped (you get an `error` event `theme_dropped` naming them).

| token | value |
|---|---|
| `bg` `surface` `fg` `muted` `accent` `danger` `warn` `ok` `border` | `#rgb`, `#rrggbb`, `#rrggbbaa`, `rgb(r,g,b)`, `rgba(r,g,b,a)` |
| `radius` | `0px` to `64px` |
| `font` | `system`, `serif`, `mono` |
| `font_size` | `11px` to `18px` |
| `density` | `compact`, `cozy` |
| `scheme` | `light`, `dark`, `system` |

## What your users can see

- The page title, the default frame name and the code the board loads do not carry our name.
- The address the frame loads from is ours, and anyone can read it in the browser's developer tools.
- Whatever a browser shows can be copied from the screen. The board's logic and your data stay on the server: the browser gets short-lived access, never your API key.

## Good to know

- Everything works with third-party cookies blocked (Safari, Firefox strict mode, Chrome's phase-out): the embed uses no cookies and no browser storage.
- The frame is sandboxed (`allow-scripts allow-same-origin allow-popups allow-forms`; forms in it never leave our page) and gets no device permissions.
- Your page's Content-Security-Policy needs `frame-src https://projects.ai-no-te.io` (and `script-src` for wherever you host this file).
- `host` must be https (http only for localhost) and must not be your own page's origin; the SDK refuses both. `itemId` is 1 to 64 characters of letters, digits and `._:-`.
- If the embed cannot start you get `error` events with a `detail` (`auth_rejected`, `session_failed` with `token_used`, `origin_not_allowed`, `unavailable`, ...). Temporary failures are retried by itself (three tries); `token_used` and `origin_not_allowed` are not.
- If your page is itself shown inside another site's frame, that site's origin must be on the allow-list too (the browser checks every ancestor).
- Your mint route must authenticate the user and choose `actor` and `read_only` itself; never take them from the request.
- Read-only: mint with `read_only: true`; changes are refused by the server whatever the page does.
- Prefer your own look? The same data is on the REST API (same key, same prices); you can build any interface you like on it.
- Each embed session and each call is metered like an API call.

Size: about 5 KB gzipped, no dependencies.

## Coming from 0.x

Your code keeps working: `embedBoard(el, options)` and the other `embed…` functions, `theme`, and the event and command names are unchanged. `trigger` now returns a promise. The default frame name is "Board" (it was "Tracker").

## Licence

Free to use, unchanged, in your own products to show Project Mate boards. It is not open source: see [LICENSE](./LICENSE). Versions before 1.0.0 were released under the MIT licence and stay under it.
