# TECHO5 add-ons

This repository holds [TECHO5](https://github.com/HuskerMinion/techo5)'s add-on catalog,
[`catalog.json`](catalog.json). It's the list of add-ons I've looked over that you can install from a
device's setup page.

**See what's available: [docs/add-ons.md](docs/add-ons.md).** It lists every add-on, what it does and
which devices it runs on.

The catalog is data, not code. It's MIT licensed, like TECHO5. Each add-on has its own license, in its
own repository.

## For owners: installing an add-on

Open the device's setup page, go to the **System** tab, and use the **Add-ons** card. It lists what the
catalog offers for your device. For each add-on it shows:
- who made it and what it does;
- the ports it opens, and whether it runs as root;
- any extra files it downloads, by name and size;
- roughly how much memory and storage it uses.

Before every install you tick a box under this warning:

> **Add-ons run on this device with access to its microphones, speaker, network and your Home Assistant
> connection.** They are made and kept by their authors, not by TECHO5. Being listed here means it was
> looked over when it was added. It doesn't mean it's safe, that it will keep working, or that later
> versions were checked. Only install add-ons from people you trust.

Listed means one version was read and tried before it went in. The device runs exactly that version's
files and opens only the ports its listing shows. How the device keeps add-ons apart is in TECHO5's
[setup guide, Add-ons](https://github.com/HuskerMinion/techo5/blob/main/docs/setup.md#add-ons).

Add-ons run on the Echo Show builds (Skylight included), the Echo Spot and the TECHO5 Dot builds. TECHO5
Panel can't run them, because Android doesn't let an app run a program it downloaded.

Firmware bugs go to [TECHO5's issues](https://github.com/HuskerMinion/techo5/issues). Problems with an
add-on go to its own repository.

## For authors: getting an add-on listed

Built something that runs on TECHO5? I'd love to list it. Here's how:

1. Put it in a public repository with a license.
2. Have CI build one static binary for `arm`, `arm64` or both, and publish them as release assets with a
   `SHA256SUMS` file. A build provenance attestation, such as `actions/attest-build-provenance`, is a
   plus.
3. Add an [`addon.json`](#addonjson) to each release, beside the binaries.
4. Open the [**Submit an add-on**](https://github.com/HuskerMinion/techo5-addons/issues/new?template=submit-addon.yml)
   form.

I review it, and when it's listed I add the entry to `catalog.json` and sign the catalog. You don't
write the entry yourself. Listing can be declined: an add-on has to be useful to a real share of TECHO5
owners, and one that's better run by hand from `rc.local` may be pointed there instead.

To talk to the device (speech, timers, entities, media, the screen), use TECHO5's add-on API:
[docs/addon-api.md](https://github.com/HuskerMinion/techo5/blob/main/docs/addon-api.md).

### What review checks

- **It runs on its own.** Static binaries that need no libraries from the device, downloaded over https.
- **No code fetched at run time.** The device runs only the files the catalog pins by hash. A plugin,
  script or binary fetched later is code nobody looked over. If it needs more than its program, bring it
  as [extra files](#extra-files).
- **No secrets, no telemetry** without the owner's say. Nothing goes anywhere the owner didn't set up,
  and no keys or accounts are built in.
- **Ports at 1024 or above**, each with a reason, unless it runs as root.
- **Root only with a clear reason**, like making a network interface for a VPN. The card shows it in
  bold.
- **Light on the flash.** See [Storage wear](#storage-wear). Say what it writes, and how often, in the
  issue.

`mkcatalog` and every device also check these, from TECHO5's
[`echod/internal/feature/addons/catalog`](https://github.com/HuskerMinion/techo5/tree/main/echod/internal/feature/addons/catalog):

| What | Rule |
| --- | --- |
| id | Lowercase letters, digits and dashes, starting with a letter, 2 to 40 characters. |
| version | `X.Y.Z`, optionally with a leading `v`, a `-prerelease` and a `_build` part. `addon.json`'s `id` and `version` match the entry exactly. |
| Downloads | Every binary, extra file and `addon.json` is an https link pinned by SHA-256 and size. A mismatch is refused. |
| Ports | `tcp` or `udp`, a single `port` or a `from`/`to` range (not both), with a `why`. None of TECHO5's own (tcp 22, 4070, 5000, 6053, 7000, 8181, 8554, 8928, 8940; udp 68, 319-320, 546, 1900, 3702, 5353, 6001-6010), none twice, none below 1024 unless root. |
| `addon.json` vs. entry | Asks for exactly the ports and root the entry lists, and names exactly the extra files the entry pins for that build. A device refuses one that differs, even when its hash matches. |
| Extra files | Plain names: letters, digits, `.`, `-`, `_` and `+`, at most 64, not starting with a dot, not ending in `.part`, not the program's name, and not another's name or the program's with a dot after it, as `x` and `x.gz`. Each given once, at most 8 for a build and 128 MB together, and every build lists the same names. |
| `memory_mb` | More than zero. A device won't install or start an add-on that leaves less than 100 MB for TECHO5. |
| JSON | Read strictly: lowercase keys, each once, no keys the format doesn't know. `addon.json` is at most 16 KB. |
| `requires` | A version using a feature beyond format 1 names it (see [Format 2 and `requires`](#format-2-and-requires)). One with extra files has `"requires": ["files"]`. |

### Storage wear

The device stores everything on flash, and every write wears it. TECHO5 itself writes about 35 MB a day.
An add-on's `state` folder (`TECHO5_ADDON_STATE`) is on that flash. Its size is capped, but how often
it's written isn't. A coming TECHO5 release measures what each add-on writes, shows it on the Add-ons
card and warns above 50 MB a day. Aim well under 10 MB.

- Put caches and scratch files in `/tmp` or memory, not `state`. `/tmp` is RAM, 32 MB shared with
  everything else, so keep it small and clean up.
- Write state when it changes, not on a timer, and not again when it's the same.
- No `fsync` in a loop. Sync once when something that matters was saved, if at all.
- Log to stdout and stderr, not your own files. TECHO5 keeps that log, capped at 256 KB with one
  rotation. Don't log every request or poll.
- Retry downloads with backoff, so a failing one isn't fetched and written over and over.
- A database should write little and seldom: batch writes, and don't keep a journal syncing all the
  time.

The issue asks for MB a day in normal use, and review checks it.

### `addon.json`

techo5-plex's, for example:

```json
{
  "id": "techo5-plex",
  "version": "0.2.0",
  "command": ["techo5-plex"],
  "args": ["-data", "{state}"],
  "ports": [
    {"proto": "tcp", "port": 32500, "why": "Plex apps control the player"},
    {"proto": "tcp", "port": 32501, "why": "its link page"},
    {"proto": "udp", "from": 32410, "to": 32414, "why": "Plex finds players"}
  ],
  "root": false,
  "page": "http://{device}:32501/",
  "memory_mb": 40
}
```

| Key | What it is |
| --- | --- |
| `id`, `version` | The add-on and this release, as listed. |
| `command` | The program's name, then any arguments that come first. The binary is installed under this name, so it's a plain name, never a path. |
| `args` | Arguments after the command. `{state}` is the add-on's own folder for what it keeps, which outlives updates. |
| `ports` | What it listens on, and why. Opened on Wi-Fi while it runs, closed when it stops. |
| `root` | `true` only if it has to run as root. Otherwise it runs as a user of its own. |
| `page` | Optional. Its own web page, linked from the card. `{device}` is the device's address as the browser reached it. |
| `memory_mb` | Roughly how much memory it uses. |
| `files` | Optional. The names of its [extra files](#extra-files). |

Check it the way a device does, from a TECHO5 checkout's `echod` folder:

```sh
go run ./cmd/mkcatalog -manifest addon.json
```

### Extra files

If your program needs files beside it, like another project's release it unpacks or a model, name them
in `addon.json`: `"files": ["netbird.tar.gz"]`. The catalog entry pins each one like the binary.

- The device downloads and checks each one, and refuses the whole install or update if one doesn't match.
- They're installed read-only (root's, `0644`) in the add-on's `bin` folder, under those names. The
  program finds that folder in `TECHO5_ADDON_BIN`, and its `state` folder in `TECHO5_ADDON_STATE`.
- An update replaces them, going back restores the old ones, and removing the add-on deletes them.
- An update that adds or changes a file asks the owner again, like a new port does.

They're keyed by the TECHO5 build, `arm` or `arm64`, whatever is inside them. NetBird's add-on pins its
own `arm` build and, under `arm`, NetBird's `linux_arm64` archive, since every device it runs on has a
64-bit kernel. One `addon.json` serves every build, so each build lists the same names. In the entry:

```json
"requires": ["files"],
"binaries": {
  "arm": {"url": "https://github.com/example/techo5-netbird/releases/download/v0.2.0/techo5-netbird-arm", "sha256": "…", "size": 9000000}
},
"files": {
  "arm": [
    {"name": "netbird.tar.gz", "url": "https://github.com/netbirdio/netbird/releases/download/vX.Y.Z/netbird_X.Y.Z_linux_arm64.tar.gz", "sha256": "…", "size": 15000000}
  ]
}
```

Your add-on can check the SHA-256 again before unpacking. It never downloads the file itself when it
runs from the catalog.

### Format 2 and `requires`

`catalog.json` is format 2 (`"format": 2`). A version can carry `requires`: the features a device has to
know to install it.

```json
{
  "version": "0.2.0",
  "requires": ["files"],
  "min_techo5": {"show": "v1.6.52"},
  "binaries": {"arm": {"url": "…", "sha256": "…", "size": 9000000}},
  "files": {"arm": [{"name": "netbird.tar.gz", "url": "…", "sha256": "…", "size": 15000000}]},
  "ports": [],
  "root": true,
  "memory_mb": 40,
  "disk_mb": 30
}
```

| Feature | Means |
| --- | --- |
| `files` | It has [extra files](#extra-files). |
| `api1` | It talks to the device through TECHO5's add-on API: commands, speech, timers, entities and media. |
| `screen1` | It also draws a page under the Add-ons tab and a card over the clock (stage 2 of the add-on API, TECHO5's docs/addon-api.md). |

A version names every feature it uses, and only those. `mkcatalog` refuses either mistake.

That's how the catalog grows without breaking devices. A device skips a version that needs a feature it
doesn't know instead of refusing the whole catalog. An add-on with no version it can read shows grayed
out, as needing a newer TECHO5. Nothing else is loosened: unknown keys are still refused everywhere
else. So a new field always comes with a new feature name.

### Two published files

Devices up to TECHO5 v1.6.53 read only format 1, strictly. One field they don't know, like `files`, and
they refuse the whole catalog. So `mkcatalog` writes two files from this one, each signed under its own
domain so neither signature works for the other:

- `catalog-v2.json`: everything, in format 2. Newer devices fetch it first.
- `catalog.json`: format 1, exactly as older devices read it. Every version that requires anything is
  left out, and so is an add-on with no version left. Newer devices fall back to it only while
  `catalog-v2.json` isn't published.

Both carry the same serial and expiry. A version once in `catalog.json` can't require something later,
because that would take it away from the devices that installed it.

### What the catalog entry adds

I write the entry from your release. Besides what `addon.json` says, it gives:
- the oldest TECHO5 version for each family it runs on (`min_techo5`: `show`, `spot`, `dot`);
- optionally, the boards it's limited to;
- roughly how much storage it uses (`disk_mb`). Its `state` folder is held to four times that, at least
  64 MB;
- for a version that draws on the screen (`screen1`), optionally an `icon`, a Material Design Icons name
  like `"mdi:chef-hat"`. I pick it when listing, never the add-on. A new icon comes with a new version.

The pins are measured from the downloaded files with `mkcatalog -pin URL=FILE` (with `-file NAME` for an
extra file), never typed by hand. A version whose release has no `addon.json` can be listed, but devices
show it without offering to install it.

### How I review a submission

Before listing a version, I:
- read the code for what it runs, reads and changes on the device;
- check what it reaches over the network, and what it sends;
- check what it stores, where, and how much;
- check what it writes to flash and how often, against [Storage wear](#storage-wear);
- check that it updates only by a new release listed here, never by fetching code itself;
- check the license;
- build or download the release, check it against its `SHA256SUMS` (and attestation, if any), and try it
  on a device.

### Once it's listed

- **A listed version never changes.** A new release is a new entry, reviewed on its own. The signing
  tool refuses a catalog that changes or drops a published version. Its name, summary and links can be
  corrected.
- **Withdrawal.** A version or a whole add-on that has to come out stays in the catalog, marked
  withdrawn with the reason. Devices that have it say it's no longer listed and suggest removing it, but
  don't remove it themselves. A withdrawn add-on isn't listed again under the same entry.
- **The signed catalog expires** a month after signing, and every TECHO5 release signs it again. After
  that, installed add-ons keep running, but nothing new is offered. A device never goes back to an older
  catalog than one it has seen.

## For the maintainer

A device installs only what this catalog lists, and trusts it only with its signature. It's signed with
TECHO5's release key and published on TECHO5's
[`addons` release](https://github.com/HuskerMinion/techo5/releases/tag/addons), as the
[two published files](#two-published-files). A change here reaches devices only once it's signed and
published. Devices never fetch anything from this repository directly.

Each push and pull request runs [check.yml](.github/workflows/check.yml). It:
- builds `mkcatalog` from TECHO5's `main`;
- checks `catalog.json` the way a device reads it, in both published formats;
- downloads every pinned file (binaries, extra files and manifests) and checks its SHA-256 and size;
- checks each pinned `addon.json` against its entry, extra file names included;
- checks that [docs/add-ons.md](docs/add-ons.md) matches `catalog.json`. After changing the catalog, run
  `python3 tools/list-addons.py` and commit the page with it.

A field or feature TECHO5's `main` doesn't know yet fails there, and `tools/check-pins.py` fails on a
feature whose downloads it hasn't been taught to check.

To publish, run TECHO5's `tools/sign-catalog.ps1` on the computer that holds the release key, with this
repository checked out beside TECHO5's (or named by `-Catalog` or `$env:TECHO5_ADDONS`). It publishes
all four files: `catalog-v2.json`, `catalog.json` and their `.sig` files.
- It signs only a catalog that's committed and at `origin/main` here, with `mkcatalog` built from a clean
  TECHO5 at its `origin/main`.
- Raise `serial` with every change.
- `tools/release.ps1` runs it with every release.
- The first signing that published `catalog-v2.json` passed `-FirstFormat2`. Every one since is checked
  against the published `catalog-v2.json` as well as `catalog.json`, and refused without it.
