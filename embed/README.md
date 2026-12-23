# ains-project-mate-embed

**[Project Mate](https://dev-projectmate.ai-no-te.io/tracker) is a hosted task queue and board for apps that run agents.** There is nothing to host: agents claim the next task over REST, SDKs or MCP, no two get the same one, tasks can wait for other tasks, a person can approve finished work, and your customers watch the board inside your product. No seat fees: US$1 per 1,000 writes, US$0.05 per 1,000 reads and US$5 per 1,000 board sessions, with a free test key. [Agent guide](https://projects.ai-no-te.io/llms.txt) · [Pricing](https://dev-projectmate.ai-no-te.io/docs/tracker/pricing) · [Status](https://dev-projectmate.ai-no-te.io/docs/tracker/status)

Put Project Mate (board, list, one item, dependency map, active sessions) inside your product. The views are hosted by us; you add one script,
one callback and one server route. You get no UI source, and nothing to keep up to date.

## Install

```
npm install ains-project-mate-embed
```

Or with a script tag, no install: `<script src="tracker-embed.min.js"></script>` (see section 3).

```
your page ──getAuthToken()──▶ your server ──POST /tracker/v1/embed/tokens (API key)──▶ tracker API
   │                                                                                   │
   └── iframe (hosted by us) ◀──── single-use token, 2 minutes ◀────────────────────────┘
```

## 1. Allow your page's origin (console, once)

Console → Project Mate → Embed → add every origin that will show the embed, exactly as `https://app.example.com`
(scheme and host, no path, no wildcard; at most 10). Sandbox accounts may also use `http://localhost:<port>`.
An origin that is not listed cannot frame the embed, and cannot get a token. The console shows your **embed id** (`e` + 16 hex).

## 2. Mint tokens on YOUR server (never in the browser)

The API key stays on your server. The token is single use and lives two minutes; it is bound to your page's origin.

```js
// Node 18+, any framework. API_KEY comes from your secret store.
import express from "express";
const app = express();

app.post("/tracker-token", requireLoggedInUser, async (req, res) => {
  const r = await fetch("https://api.example.com/tracker/v1/embed/tokens", {
    method: "POST",
    headers: {
      authorization: `Bearer ${process.env.TRACKER_API_KEY}`,
      "content-type": "application/json",
      "ains-workspace": "default",            // the workspace this person sees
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

A token is for one page load: call your route each time (the SDK does, see below). Do not cache or log tokens.

## 3. Embed

Plain page, no bundler: load the hosted SDK file with a script tag. It defines the global `TrackerEmbed`.

```html
<div id="tracker" style="height: 640px"></div>
<script src="https://YOUR-HOST/path/to/tracker-embed.min.js"></script> <!-- full URL of the hosted file, or the CDN copy: https://cdn.jsdelivr.net/npm/ains-project-mate-embed/dist/tracker-embed.min.js -->
<script>
  TrackerEmbed.init({
    host: "https://api.example.com",
    embedId: "e0123456789abcdef",
    getAuthToken: () => fetch("/tracker-token", { method: "POST" }).then((r) => r.json()).then((j) => j.token),
    theme: { accent: "#0b5fff", radius: "8px", font: "system", density: "cozy" },
  });
  const board = TrackerEmbed.embedBoard(document.getElementById("tracker"));
  board.on("item_selected", ({ id }) => console.log("selected", id));
</script>
```

With a bundler (`npm install ains-project-mate-embed`): the bare import only works there, since a browser cannot resolve a package name by itself.

```js
import { init, embedBoard } from "ains-project-mate-embed";
init({ /* same options as above */ });
const board = embedBoard(document.getElementById("tracker"));
```

### API

| Call | What it does |
|---|---|
| `init({host, embedId, getAuthToken, theme?, locale?})` | once per page. `host` must be https (http only for localhost). `locale` is `"en"` or `"ja"`. |
| `embedBoard(el, opts?)` `embedList(el, opts?)` `embedMap(el, opts?)` `embedSessions(el, opts?)` | one view in `el` |
| `embedItem(el, {itemId, ...})` | one item |
| `handle.on(type, cb)` / `handle.off(type, cb)` | events from the embed |
| `handle.trigger(type, payload?)` | commands to the embed |
| `handle.destroy()` | removes the frame and stops listening |

Options: `theme`, `filter`, `projectId`, `autoHeight` (grow with content), `title` (frame title for screen readers).

`getAuthToken` is called when the embed first asks and again before the session ends (about a minute before) and after a
refused call. Calls at the same moment are merged into one. If it throws, you get an `error` event with code `auth_failed`.

### Commands (`handle.trigger`)

| type | payload |
|---|---|
| `navigate` | `{view: "board"\|"list"\|"item"\|"map"\|"sessions", item_id?, project_id?}` |
| `filter` | `{status?, priority?, tag?, assignee?, q?, project_id?}` (an empty object clears it) |
| `theme` | any valid theme tokens (including `scheme: "light"\|"dark"\|"system"`), applied live |
| `locale` | `{locale: "en"\|"ja"}`, applied live |
| `refresh` | `{}` |

Commands sent before the embed is ready are held and sent in order.

### Events (`handle.on`)

| type | payload |
|---|---|
| `loaded` | `{view}` the data is on screen |
| `item_selected` | `{id}` |
| `item_changed` | `{id, version}` a change was saved |
| `resize` | `{height}` content height in px (use with `autoHeight`) |
| `error` | `{code, detail?}` e.g. `session_failed` (`detail`: `token_used`, `token_expired`, `origin_not_allowed`, ...), `auth_failed`, `theme_dropped`, `auth_loop` |

### Theme tokens

Only these; anything else is dropped (you get an `error` event `theme_dropped` naming them).

| token | value |
|---|---|
| `bg` `surface` `fg` `muted` `accent` `danger` `warn` `ok` `border` | `#rgb`, `#rrggbb`, `#rrggbbaa`, `rgb(r,g,b)`, `rgba(r,g,b,a)` |
| `radius` | `0px` to `64px` |
| `font` | `system`, `serif`, `mono` |
| `font_size` | `11px` to `18px` |
| `density` | `compact`, `cozy` |
| `scheme` | `light`, `dark`, `system` |

## Good to know

- Everything works with third-party cookies blocked (Safari, Firefox strict mode, Chrome's phase-out): the embed uses no cookies and no browser storage.
- The frame is sandboxed (`allow-scripts allow-same-origin allow-popups allow-forms`; forms in it never leave our page) and gets no device permissions.
- Your page's Content-Security-Policy needs `frame-src https://api.example.com` (and `script-src` for wherever you host this file).
- `host` must be https (http only for localhost) and must not be your own page's origin; the SDK refuses both. `itemId` is 1 to 64 characters of letters, digits and `._:-`.
- If the embed cannot start you get `error` events with a `detail` (`auth_rejected`, `session_failed` with `token_used`, `origin_not_allowed`, `unavailable`, ...). Temporary failures are retried by itself (three tries); `token_used` and `origin_not_allowed` are not.
- If your page is itself shown inside another site's frame, that site's origin must be on the allow-list too (the browser checks every ancestor).
- Your mint route must authenticate the user and choose `actor` and `read_only` itself; never take them from the request.
- Read-only: mint with `read_only: true`; changes are refused by the server whatever the page does.
- Prefer your own look? The same data is on the REST API (same key, same prices); you can build any interface you like on it.
- Each embed session and each call is metered like an API call.

Size: under 3 KB gzipped, no dependencies.
