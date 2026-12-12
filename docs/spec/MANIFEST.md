![The PortableWeb loop: you ask an AI to build interactive web content, it is generated, you pack it as a single .pweb file, and it runs everywhere — phone, Mac, PC, or shared with a friend.](https://portableweb.org/flow.svg)

# PortableWeb Manifest Schema

**Version:** 0.2 (Draft)
**Status:** Pre-release. Breaking changes may occur until v1.0.
**Date:** 2026-11-11
**Editor:** Omprakash Selvaraj
**Canonical URL:** <https://portableweb.org/spec/MANIFEST.md> (this is the maintained copy; readable page: <https://portableweb.org/spec/>)  
**Archive:** [Zenodo record 20618881](https://zenodo.org/records/20618881)
**IETF Internet-Draft:** [draft-selvaraj-portableweb-format-02](https://datatracker.ietf.org/doc/draft-selvaraj-portableweb-format/)

---

*This document defines the manifest schema for the Portable Web Content Format (PortableWeb). For the container format, see `CONTAINER.md`.*

---

## 1. Overview

Every PortableWeb bundle contains a `manifest.json` file at its archive root.
The manifest is the bundle's metadata: it identifies the package, declares
its entry point, declares its storage model and requested capabilities, and
carries rights and authorship information.

Where a manifest field has an equivalent in the
[Web Application Manifest](https://www.w3.org/TR/appmanifest/), this
specification reuses the established semantics rather than inventing
incompatible ones. The manifest declares the bundle's *maximum capability
request*; declarations are inputs to viewer policy, never grants (§7).

This document defines the manifest schema for format version 0.2.

## 2. Format

The manifest **MUST** be a valid JSON document encoded as UTF-8 without a
byte order mark. The top-level value **MUST** be an object.

## 3. Required fields

| Field | Type | Description |
|---|---|---|
| `spec_version` | string | The PortableWeb format version this bundle targets. Format: `"MAJOR.MINOR"`. For bundles conforming to this document, the value is `"0.2"`. |
| `id` | string | The **package identifier**: a globally unique identifier in reverse-domain form (e.g. `"org.example.my-bundle"`). Lowercase, alphanumeric, dots, and hyphens only. Identifies the package and its update lineage. It is **not** a runtime origin, **not** a storage key on its own, and **not** proof of authorship (see §4.1). |
| `version` | string | The bundle's own version, following [Semantic Versioning 2.0](https://semver.org/) (e.g. `"1.0.0"`). |
| `title` | string | A human-readable title for the bundle (equivalent to Web Application Manifest `name`). Max 200 characters. |
| `entry` | string | The path within the bundle to the HTML file the viewer loads first. **MUST** end in `.html` or `.htm`. **MUST NOT** start with `/`. |

### 3.1 Identity semantics

The `id` field identifies the *package and its update lineage* only. Two
bundles with the same `id` are versions of the same package. Distinct
identity concepts are defined in the Internet-Draft §5:

- **Runtime instance identity** is assigned by the viewer, never declared
  in the manifest, and is the correct key for runtime origin, permission
  grants, and external storage. Viewers **MUST NOT** key security state on
  `id` alone — independent copies of a bundle would otherwise share state.
- **Publisher identity** is established through signing (companion
  `SIGNING` specification), never inferred from `id`.
- Identity **MUST NOT** be derived solely from filename or path; a copy
  imported into a viewer is a new runtime instance and does not inherit
  the original's grants or storage.
- The **application digest** (Internet-Draft §5.3) — SHA-256 over every
  non-folder entry outside `userdata/` (and outside the signature region,
  once the companion `SIGNING` specification reserves one), names NFC-normalized and sorted as
  UTF-8 bytes, each name and its uncompressed data preceded by a 64-bit
  big-endian length — identifies the application content. It identifies
  content, not its author.
- A viewer that keeps a **library** of the bundles a user opened
  (Internet-Draft §5.4) gives each kept copy an opaque instance identifier
  that keys all its state; a user-chosen **name** is only a label. Opened
  files are matched against the library by `id`, application digest and
  `version`: same digest → open the existing instance or add a new one
  (when the file carries different content, a viewer **MAY** also offer to
  place its `userdata/` into one instance the user picks, keeping that
  instance's viewer storage and grants, with undo);
  same `id`, newer `version` → offer an update; never a downgrade.
- An **update** (Internet-Draft §5.5) needs explicit user action. It
  replaces the application region and keeps the instance's own
  `userdata/` — unless the user, offered the choice for a single
  instance, takes the incoming file's (a viewer **MAY** offer this when
  the incoming content differs; never the default); the instance's viewer storage, cookies, caches and
  credentials **MUST** be cleared, except keys **both** versions declare
  in `storage.retained` (§6). Grants for unchanged declarations may be
  kept; anything new is asked again.

## 4. Recommended and optional fields

Fields marked (R) are recommended; the rest are optional.

| Field | Type | Description |
|---|---|---|
| `description` (R) | string | A short description of the bundle. Max 1000 characters. |
| `author` (R) | object | An object with `name` (required), `email` (optional), and `url` (optional). |
| `created` (R) | string | When **this version** of the bundle was made, as an ISO 8601 date-time (e.g. `"2026-07-24T00:00:00Z"`). The manifest describes one version, so a new `version` **SHOULD** carry a new `created`; it is not the date the bundle was first made. Viewers **MAY** use it to order bundles (for example when restoring a backup) and **SHOULD** show it with the version. |
| `icons` (R) | array | Icon declarations (§5). |
| `permissions` | object | Declared capabilities (§7). If omitted, all permissions default to their specified default values. |
| `storage` | object or string | Storage declaration (§6). If omitted, all state is viewer storage. |
| `rights` | object | Copyright and license information (§8). |
| `viewport` | object | Hints to the viewer for initial window sizing (§9). |
| `content_type` | string | A hint describing the nature of the content. Recommended values: `"game"`, `"presentation"`, `"book"`, `"simulation"`, `"tool"`, `"report"`, `"visualization"`, `"education"`. |
| `short_name` | string | A short form of the title for constrained UI surfaces (Web Application Manifest `short_name` semantics). Max 30 characters. |
| `lang` | string | Primary language of the manifest's human-readable fields, as a BCP 47 language tag. |
| `dir` | string | Base text direction for human-readable manifest fields: `"ltr"`, `"rtl"`, or `"auto"`. |
| `icon` | string | **Deprecated 0.1 form:** path to a single square icon. Viewers **MUST** still accept it; `icons` takes precedence when both are present. |

### 4.1 Custom fields

Authors and tools **MAY** add their own data to the manifest under a
top-level key that is a reverse-domain name they control (it contains at
least one `.`), for example:

```json
"org.example": { "build": "2026-11-08", "level-pack": "spring" }
```

Field names defined by this specification never contain a `.`, so such
keys cannot collide with future fields. Viewers **MUST** ignore custom
fields under keys they do not control. A viewer **MAY** act on fields
under its own reverse-domain key — for example, a viewer published as
`org.example.viewer` reading `"org.example.viewer": { … }` — to adjust its
own behaviour, but **MUST NOT** use any custom field to grant a
capability, skip or answer a permission request, relax the sandbox, or
treat the bundle as trusted: the field is written by whoever made the
file. Such fields are not part of this specification, and other viewers
ignore them. Repackaging tools **MUST** preserve custom fields (§12). The
manifest is readable by anyone holding the file, so custom fields
**MUST NOT** carry secrets.

## 5. The `icons` array

Each element is an object with
[Web Application Manifest](https://www.w3.org/TR/appmanifest/) icon
semantics:

| Field | Type | Description |
|---|---|---|
| `src` | string | Package-relative path to the icon resource. **MUST** resolve within the package boundary. External URLs **MUST NOT** be used and **MUST** be rejected. |
| `sizes` | string | Space-separated dimensions (e.g. `"48x48 96x96"`), or `"any"` for scalable formats. |
| `type` | string | The icon's media type (e.g. `"image/png"`, `"image/svg+xml"`). |
| `purpose` | string | Icon purpose hint (e.g. `"any"`, `"maskable"`, `"monochrome"`). |

SVG icons **MUST NOT** contain script and **MUST NOT** reference external
resources; viewers **MUST** render icons in a context where neither is
possible.

## 6. The `storage` object

Bundle content uses standard `localStorage` and IndexedDB; the viewer
supplies the backing implementation. By default all state is **viewer
storage**: kept by the viewer for the runtime instance, outside the file,
never written into it. `storage` declares which state is the user's
content (**document data**, saved in `userdata/` and travelling with the
file) and which viewer storage is **retained** (kept when the instance
is updated). It replaces the 0.1 `permissions.storage` string.

The value is `"none"` or an object:

| Field | Type | Description |
|---|---|---|
| `document` | object | Document data, persisted in the `userdata/` region (`CONTAINER.md` §7). |
| `retained` | object | Viewer storage retained when the instance is updated (§3.1). |

Each is an object with optional `localStorage` (key patterns: an exact
key, or a prefix with one trailing `*`; `*` elsewhere is literal) and
`indexedDB` (`"database/store"` or `"database/*"`; the database name is
literal) arrays.

```json
"storage": {
  "document":    { "localStorage": ["entry.*"], "indexedDB": ["journal/photos"] },
  "retained": { "localStorage": ["ui.*"] }
}
```

- A bare `"*"` (or an empty database name) **MUST** be ignored and
  **SHOULD** be reported by validators: it would put credentials into the
  file or keep them across updates. Malformed patterns are ignored; a
  malformed `storage` value never stops a bundle opening and counts as no
  declaration.
- **Document data** is read from `userdata/` before content runs and
  persisted back to it. Nothing unlisted is ever written to the file.
- **Retained keys** stay in viewer storage: never written to the file, never
  shared or exported. On update they are kept if both versions declare
  them; all other viewer storage is cleared. A key matching both lists is
  document data. They are for non-sensitive data the user would otherwise
  lose on update: settings, progress, cached public data.
- Credentials, tokens and session state **MUST NOT** be declared as
  document data or as retained, nor data fetched with the user's
  credentials as retained. Caches **SHOULD NOT** be document data.
- `"none"`: no persistent state. No declaration: all state is viewer
  storage and the viewer never writes the file.

**Degradation rule:** a viewer that supports storage but cannot write
`userdata/` (no embedded persistence, or a non-writable file handle:
read-only media, sandboxed copy, streamed source) **MUST NOT** refuse to
open the bundle — it **MUST** keep document data in viewer storage for the
session and **SHOULD** offer export of an updated bundle.

Unknown members of `storage`, including a `model` member from earlier 0.2
drafts, are ignored. **Compatibility:** the 0.1 form
`permissions.storage` with values `"none"` / `"isolated"` remains
accepted; `"isolated"` equals no declaration. When both forms are
present, the top-level `storage` wins.

## 7. The `permissions` object

Permissions are **declared upfront in the manifest, not requested at
runtime.** Any permission not declared is denied. A declaration is the
bundle's maximum capability request — an input to viewer and user policy,
never an automatic grant. Viewers **SHOULD** show the user which
permissions a bundle has declared when the bundle is first opened.

| Permission | Type | Default | Meaning |
|---|---|---|---|
| `internet` | boolean, string, or object | `false` | Allow network access: any request method, request bodies and WebSockets. In object form, an optional `origins` array limits it to those sites (§7.2). Archival bundles **SHOULD** keep this `false`. |
| `internet.read`, `internet.write`, `network` | — | — | **Deprecated aliases** of `internet` (the 0.2 drafts' split keys and the 0.1 boolean). Viewers **MUST** still accept them and merge them into one `internet` declaration (§7.2). |
| `camera` | boolean or string | `false` | Allow `getUserMedia` video access. String value is the justification shown to the user. |
| `microphone` | boolean or string | `false` | Allow `getUserMedia` audio access. |
| `geolocation` | boolean or string | `false` | Allow the Geolocation API. |
| `clipboard_read` | boolean, string, or object | `false` | Allow reading the clipboard programmatically (`navigator.clipboard.readText()` / `read()`). Pasting by a user action (keyboard, menu) never requires it. |
| `clipboard_write` | boolean | — | **Accepted, no effect.** Writing text to the clipboard in response to a user activation is available to every bundle, as on the Web. Viewers **MUST NOT** prompt for it. |
| `notifications` | boolean, string, or object | `false` | Allow showing system notifications through the `Notification` API **while the bundle is open**. Viewers **MUST NOT** show notifications on behalf of a bundle that is closed, and **SHOULD** identify the bundle (its name and icon) in each notification. |
| `nearby` | boolean, string, or object | `false` | Allow exchanging messages with pwebs on nearby devices (`navigator.portableweb.nearby`) — over Bluetooth, without the internet. Any pweb naming the same service meets (default: the bundle's own `id`); each side learns the other's declared `id`, `version` and `title` and decides whom to accept. To be defined in a companion specification. |
| `fullscreen` | boolean | `true` | Allow the Fullscreen API. Default-on because of low risk. |
| `peers` | boolean | `false` | Allow inter-bundle communication via local channels. Defined in the companion COMMS specification. |
| `storage` | string | `"isolated"` | **Deprecated 0.1 form** of the storage declaration; see §6. |

Web-platform features that need no declaration (for example the screen
wake lock and speech synthesis) are a matter of the runtime profile, not
the manifest. Viewers **MUST NOT** provide speech *recognition* that sends
audio to a remote service outside the bundle's declared `internet` access.

There is deliberately no read-only network permission: any permitted
request — including a safe-method request such as an HTTP GET — can carry
data encoded in its URL. The meaningful limit is **which sites** a bundle
may reach (§7.2), not which methods it may use.

### 7.1 Required and optional declarations

Every declaration is **optional** by default: if the capability is denied
or unimplemented, the bundle still opens and the capability fails with the
standard web-platform denial for that API (`NotAllowedError`, rejected
fetch, etc.) — no novel error types. Authors are expected to handle these
ordinary failure paths.

A bundle **MAY** mark a permission as **required** using object form:

```json
"permissions": {
  "camera": { "required": true, "justification": "Scans QR codes" }
}
```

The object form accepts `required` (boolean, default `false`) and
`justification` (string, shown to the user). A boolean or string
declaration is equivalent to object form with `required: false`.

Viewer behavior:

- If a **required** capability is unsupported or denied, the viewer
  **MUST NOT** run the bundle as if nothing were wrong: it **MUST**
  either refuse to open, or clearly warn the user before opening with the
  capability unavailable.
- An **unknown** permission key in optional form **MUST** be ignored (the
  bundle opens; the capability is denied). An unknown key marked
  `required: true` **MUST NOT** be silently ignored — it is handled as an
  unsupported required capability.
- A required marking never weakens deny-by-default: it changes what the
  viewer tells the user, not what the bundle is granted.

Future versions may define additional permission keys.

### 7.2 The `internet` site list

```json
"internet": {
  "justification": "Loads and saves your issues",
  "origins": ["api.github.com", "https://*.githubusercontent.com", "http://localhost:8080"]
}
```

- Each entry is a host (implying `https://`), `https://host`, `http://host`,
  a leading-wildcard subdomain pattern (`https://*.example.com`, which does
  not match `example.com` itself), and an optional explicit port. Paths,
  queries, credentials, other wildcards and a bare `*` are invalid.
  Invalid entries are ignored; if no valid entry remains, **no** site is
  allowed (fail closed).
- Without `origins`, the permission covers any site.
- With `origins`, viewers **MUST NOT** let bundle content reach any other
  host by any means the viewer controls — including requests the web
  engine makes on its own and peer-to-peer channels such as WebRTC.
  Viewers **SHOULD** show the listed sites when asking the user, and
  **MUST** ask again if a bundle later declares a different list.
- Viewers **MAY** treat responses from explicitly listed sites as
  CORS-allowed for that bundle (some services, such as OAuth device-flow
  endpoints, expect native clients and send no CORS headers).
- Merging deprecated aliases: the declaration covers any site if any of
  `internet`, `internet.read`, `internet.write` or `network` is declared
  without a list; otherwise it covers the union of their lists.

## 8. The `rights` object

| Field | Type | Description |
|---|---|---|
| `copyright` | string | Human-readable copyright notice (e.g. `"© 2026 Jane Doe"`). |
| `license` | string | An [SPDX license identifier](https://spdx.org/licenses/) (e.g. `"MIT"`, `"CC-BY-4.0"`, `"CC0-1.0"`, `"proprietary"`). |
| `license_url` | string | URL to the full license text. |
| `contact` | string | Contact for licensing inquiries. |

## 9. The `viewport` object

| Field | Type | Description |
|---|---|---|
| `preferred_width` | integer | Suggested initial window width in CSS pixels. |
| `preferred_height` | integer | Suggested initial window height in CSS pixels. |
| `resizable` | boolean | Whether the viewer window should be resizable. Default: `true`. |
| `min_width` | integer | Minimum window width in CSS pixels. |
| `min_height` | integer | Minimum window height in CSS pixels. |
| `orientation` | string | `"any"` (default), `"portrait"` or `"landscape"`. On devices that show one bundle full screen (phones, tablets), the viewer **SHOULD** hold the screen in this orientation while the bundle is shown. Desktop viewers ignore it. |

These are hints, not requirements. Viewers may respect or override them
based on the user's environment. Sizes are integers from 100 to 10000; a
value outside that range, of the wrong type, or an unknown `orientation`
is ignored, never an error.

## 10. Example: minimal valid manifest

```json
{
  "spec_version": "0.2",
  "id": "org.example.minimal",
  "version": "1.0.0",
  "title": "Minimal Example",
  "entry": "index.html"
}
```

## 11. Example: full manifest

```json
{
  "spec_version": "0.2",
  "id": "org.example.field-journal",
  "version": "2.0.0",
  "title": "Field Journal",
  "short_name": "Journal",
  "description": "A personal field journal with photos and notes.",
  "content_type": "tool",
  "lang": "en",
  "dir": "ltr",
  "author": {
    "name": "Jane Doe",
    "email": "jane@example.com",
    "url": "https://janedoe.example.com"
  },
  "created": "2026-07-24T00:00:00Z",
  "icons": [
    { "src": "assets/icon.svg", "sizes": "any", "type": "image/svg+xml" },
    { "src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png" }
  ],
  "entry": "index.html",
  "storage": {
    "document": {
      "localStorage": ["entry.*"],
      "indexedDB": ["journal/photos"]
    },
    "retained": { "localStorage": ["ui.*"] }
  },
  "permissions": {
    "camera": { "required": false, "justification": "Attach photos to entries" },
    "fullscreen": true
  },
  "rights": {
    "copyright": "© 2026 Jane Doe",
    "license": "CC-BY-4.0",
    "license_url": "https://creativecommons.org/licenses/by/4.0/"
  },
  "viewport": {
    "preferred_width": 1280,
    "preferred_height": 800,
    "resizable": true,
    "min_width": 800,
    "min_height": 600
  }
}
```

## 12. Validation

Viewers and tools **SHOULD** validate manifests against the schema before
opening a bundle. A versioned, formal JSON Schema document for this
manifest will be published at
`https://portableweb.org/spec/manifest.schema.json`, alongside reference
bundles, invalid test bundles, and a conformance test suite.

Viewers **SHOULD** ignore unknown top-level manifest fields, and
repackaging tools **SHOULD** preserve fields they do not understand.

## 13. Changelog

- **0.2, unreleased revisions** (2026-12-11, later) — `nearby` is no
  longer experimental (Oms). Its API and protocol are still to be
  specified in a companion specification; AUTHORING §10 describes them.
  No change to the manifest's form.
- **0.2, unreleased revisions** (2026-12-11) — §3.1: a viewer **MAY**
  let the user take the incoming file's `userdata/` on an update (one
  instance at a time, never the default) and, for a file of the same
  application with different content, place its `userdata/` into a chosen
  instance (keeping that instance's viewer storage and grants, with undo).
  The application digest excludes the signature region once `SIGNING`
  reserves one. No change to the manifest's form.
- **0.2, unreleased revisions** (2026-12-03) — Custom fields (§4.1): a
  viewer may act on fields under its own reverse-domain key for its own
  behaviour, never to grant a capability, skip a permission request,
  relax the sandbox or trust the bundle; viewers still ignore every other
  custom key. No change to the manifest's form.
- **0.2, unreleased revisions** (2026-11-28) — `created` is defined as the
  date **this version** was made (a new `version` gets a new `created`),
  not the date the bundle was first made; 0.1 left it open. Viewers may
  order bundles by it. No change to the field's form.
- **0.2, unreleased revisions** (2026-11-21, last) — `nearby`
  (experimental): the local network is **withdrawn** (parked; Bluetooth
  only again). Removed: the `transport` option on `host()` / `discover()`,
  `peer.transport`, `found.transport`, `conn.transport`, and the 16 MB
  message size (messages are ≤ 60 KB). Named services, the other side's
  declared app and remembered pairing stay. No manifest change.
- **0.2, unreleased revisions** (2026-11-21, later) — `nearby`
  (experimental): remembered pairing — `remember` / `acceptKnown` on
  `host()`, `remember` on `connect()`, `peer.paired` / `conn.paired`,
  `nearby.paired()` / `forget()`; kept by the viewer per copy, never in
  the file. No manifest change.
- **0.2, unreleased revisions** (2026-11-21) — `nearby` (experimental) is
  no longer limited to copies of one bundle: services are named and shared,
  each side sees the other's declared `id`, `version` and `title` (the
  local network was added too, then withdrawn — see above). The runtime exposes the bundle's own `id`,
  `version` and `title` (`navigator.portableweb.app`).
- **0.2, unreleased revisions** (2026-11-11) — Permissions: new
  `clipboard_read`; `clipboard_write` accepted with no effect (writing after
  a user activation is available to every bundle); `notifications` takes
  the object form and is limited to while the bundle is open, with the
  bundle identified; `nearby` listed as experimental. Features with no
  permission key belong to the runtime profile; no remote speech
  recognition outside declared network access. New `viewport.orientation`
  (§9) and range rules for size hints. Custom fields under reverse-domain
  keys (§4.1).
- **0.2** (2026-07-24) — Aligned with
  [draft-selvaraj-portableweb-format-02](https://datatracker.ietf.org/doc/draft-selvaraj-portableweb-format/).
  `spec_version` is now `"0.2"`. `id` redefined as the package identifier
  with explicit identity/copy semantics (§3.1). Singular `icon`
  deprecated in favor of an `icons` array with Web Application Manifest
  semantics (§5). New optional `short_name`, `lang`, `dir`. New top-level
  `storage` object: viewer storage by default, `storage.document`
  allowlist for data saved in the file, `storage.retained` for viewer
  storage kept on update, `"none"`; replaces `permissions.storage`
  (`"isolated"` remains a deprecated alias) with a normative degradation
  rule (§6). Application digest, viewer libraries and update semantics
  (§3.1).
  Permission declarations gain an object form with `required` and
  `justification`; required-vs-optional processing rules added (§7.1).
  Network access is one `internet` permission with an optional `origins`
  site list (§7.2). The 0.1 `network` boolean and the earlier
  `internet.read` / `internet.write` split remain deprecated aliases; a
  read-only tier was dropped because a GET can carry data out as well as a
  POST — the limit that protects users is which sites.
- **0.1** (2026-05-24) — Initial draft. Added `content_type` recommended field
  and `peers` permission; aligned with
  [draft-selvaraj-portableweb-format-01](https://www.ietf.org/archive/id/draft-selvaraj-portableweb-format-01.html).
