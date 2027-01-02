# Changelog

All notable changes to Jellyball are documented in this file.
The format is loosely based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [3.3.0] - 2027-01-02

This is the first release since 3.2.1. It also brings the 3.2.2 fix, which was
never published on its own: a provider's web page is no longer mistaken for a
stream, so a channel does not cycle through dead candidates showing No Signal.

### Added

- Bulk Team Management has a Rescrape button that re-searches every selected
  channel at once, the same as pressing Rescrape on each card.
- Opt-in "Canadian Sports Channels" (issue #74: TSN1-5, TSN 4K, Sportsnet
  Ontario, East, West, Pacific, One and 360, CBC Television) and "French Sports
  Channels" (issue #80: beIN Sports 1-3 and MAX 4-10 France, Canal+, Canal+ Foot,
  Sport, Sport 360 and Formula 1, RMC Sport 1, Eurosport 1-2 France, L'Equipe)
  under "More leagues & channel groups". A channel in these groups looks for its
  own language first, whatever the Stream Language setting says, so a French
  channel works with the default English setting. Nothing changes until a group is
  turned on.
- More opt-in soccer leagues under "More leagues & channel groups": LaLiga,
  Bundesliga, Serie A, Ligue 1, UEFA Europa League and UEFA Conference League.
  Like the Premier League and Champions League, their teams are bundled with
  Jellyball under ESPN team ids and game times come from ESPN fixtures; a club
  in a UEFA competition gets its own channel there, for example "Real Madrid"
  and "Real Madrid (Champions League)". Nothing changes until a league is turned on.
- Team channels' guide entries name the game ESPN lists, for example "Sacramento
  Kings at Miami Heat" instead of "Miami Heat Scheduled Event", and the game is
  categorised as Sports so Jellyfin clients list it with the other sports
  programmes. The standby block before the game says which game is next. Teams
  without a name from ESPN keep the old titles.

### Fixed

- DaddyLive finds streams again. Since December 2026 its default player (and
  the "hub" and "watch" players) answer the playlist only after a Cloudflare
  Turnstile check; Jellyball now tries the watch page's Player 4 first, which
  embeds another host's player without one, and the default player after it
  (`DADDYLIVE_PLAYERS`, default `player,stream`).
- The Docker image builds again with Playwright 1.65 and newer. Its bundled
  node driver needs `libatomic.so.1`, which the slim base image does not
  carry, so `libatomic1` is now installed alongside curl and ffmpeg.
- The Sports Catalog's list of opt-in groups now names the channels in each group,
  and the catalog filter finds them while the group is still off: typing "F1"
  leads to Sky Sports F1 in "UK Sports Channels", which was there but nothing said
  so (issue #79).
- New channels and games no longer stay empty in Jellyfin's guide for up to a
  day. Jellyfin keeps the downloaded XMLTV file for an hour and a guide refresh
  inside that hour re-reads the old file, so after each refresh Jellyball now
  refreshes once more when that hour is over (`JELLYFIN_XMLTV_FOLLOW_UP_SECONDS`,
  default 3720, `0` turns it off).
- Multi-View works again with ffmpeg 9.1, which rejects the
  `-thread_queue_size` input option the multiview command used to pass and
  killed the run before it produced segments. The option is gone; it only
  sized the input packet queue.

## [3.2.2] - 2026-11-07

### Fixed

- A web page is no longer accepted as a stream. Stream checks counted any
  capital "G" near the end of a page as video, so some providers' home or player
  pages became stream candidates: a channel looked found, then cycled through
  them showing No Signal ("Upstream playlist is not HLS ... text/html"). Those
  pages are now rejected when found, so the dashboard and logs show that no
  provider has a playable stream instead.

## [3.2.1] - 2026-11-07

### Fixed

- Live games are searched first after startup. Team channels whose game is on
  another day no longer search every provider when Jellyball starts (they used
  to queue dozens of searches ahead of the games on now), and a search for a game
  (a team channel in its game window, or a network channel following a game) gets
  the next free provider slot before a 24/7 channel's search.
- A provider page that lists games in one table no longer makes every game on
  it match the team or game in its first row (iSportSurge returned 60 games
  for Oregon at Ohio State, and timed out opening them, instead of the one).

## [3.2.0] - 2026-11-07

### Changed

- Network channels follow the game. While ESPN's scoreboard says a game is on
  a network (in progress, or starting within 20 minutes), the ABC, CBS, NBC,
  FOX, ESPN, FS1, SEC Network, Big Ten Network and other network channels
  search the event providers for that game, the same way a team channel does;
  cable networks keep their own linear stream as a fallback. When several games
  share a network (regional NFL on CBS or FOX), the one with a team you have a
  channel for wins. ABC, CBS, NBC, FOX and The CW show No Signal between games
  instead of a local station's news stream (`NETWORK_AFFILIATE_FALLBACK=1`
  keeps the old behaviour). A game search only opens provider listings that
  name both teams, so a channel showing Oregon at Ohio State never picks up
  another Ohio State or Oregon game.

## [3.1.1] - 2026-11-07

### Changed

- New Jellyball logo: the crystal football now has laces and a brighter
  purple-and-cyan finish. Every image asset is regenerated from it (README
  logo, dashboard favicons, app and tray icon, Windows icons, the No Signal
  screen). The square icons now show the whole ball instead of cutting its
  tips off.

## [3.1.0] - 2026-11-07

### Added

- Optional per-app DNS: `DNS_SERVERS` (for example `8.8.8.8,9.9.9.9`) or
  `DNS_OVER_HTTPS` (for example `https://dns.google/dns-query`) make Jellyball
  resolve internet names through those resolvers, so a DNS filter on your own
  network does not block stream hosts for Jellyball without opening it for
  the whole network. Off by default. Local names keep the system resolver, a
  resolver outage falls back to it, and the startup report shows which DNS is
  in use. The headless Chromium and ffmpeg still use the system resolver.
- Stream language preference (Settings tab, Stream Language). Pick your
  languages in order; "Prefer" ranks streams in them first and keeps others as
  a last resort, "Only" never uses a stream known to be in another language
  (for example ESPN Latino or ESPN Brasil when you chose English). The language
  comes from iptv-org's language tags or from markers in the stream title;
  streams that do not say are always kept. Saving applies to existing
  candidates at once and re-searches the 24/7 channels. `STREAM_LANGUAGES` and
  `STREAM_LANGUAGE_MODE` in .env set the defaults (English, prefer).

### Fixed

- 24/7 network channels find streams again: NBC, ABC, CBS and FOX now use the
  local-affiliate streams that iptv-org lists (for example NBC KNTV, ABC KGTV),
  because Jellyball reads iptv-org's full language-grouped index instead of only
  its sports playlist. In a test against a real setup 14 of 16 always-live
  channels had working streams, up from 4. Spin-offs that share a network's name
  (NBC Comedy Vault, ABC Entertains, Fox Soul) are not used, and only the best
  few matches are checked per search (`IPTV_ORG_VERIFY_LIMIT`, default 12).

## [3.0.2] - 2026-11-05

### Added

- Opt-in CFL and PWHL teams (issue #45), turned on the same way. ESPN stopped publishing CFL schedules after 2022 and has no PWHL data, so these channels have no game times: they keep searching for the team throughout the league season instead of only around games.
- A WARNING (`Event loop blocked for N s`, naming the running task and the code it is stuck in) is logged when the server loop is blocked for more than a second, and again when it recovers. New settings CPU_PARSE_WORKERS and GIL_SWITCH_INTERVAL_MS; docs/DOCKER.md has recommended CPU, memory and concurrency settings for 150+ channels.
- Opt-in soccer leagues (issue #46): MLS, English Premier League and UEFA Champions League teams can be turned on under "More leagues & channel groups" in the Sports Catalog. Nothing changes for existing setups until a league is turned on; the lists are bundled with Jellyball and use ESPN team ids, and game times come from ESPN fixtures.
- Opt-in "UK Sports Channels" group (issue #46): always-live Sky Sports (Main Event, Premier League, Football, Cricket, Golf, F1, Action, Tennis, Mix, News, Racing), TNT Sports 1-4 UK and Premier Sports 1-2, each matching only its own provider listing. The US TNT Sports channel no longer picks up provider channels named like "TNT Sports 1 UK".

### Fixed

- When a provider's site is unreachable, blocked or moved and its address comes from an
  `AGGREGATOR_<n>_URL` line in your `.env`, the log now says so: such a line overrides the
  built-in default, so an old domain stays in use after the app ships a new one.
- Team titles with accents ("Montréal") now match their plain spelling.
- Streams a provider found for a game listed as a card with a generic "Watch" link (iSportSurge, and any aggregator matched on the card text) are no longer dropped before becoming candidates, so a channel gets every verified stream for the game as a standby. The log now says at INFO why returned streams were dropped and how many candidates a scrape produced (#48).
- The dashboard (GET /) could take minutes to load with many channels while /healthz and /api/status answered at once (issues 49 and 52). The provider statistics query behind the Performance tab scaled with the square of the stored history (30,000 rows took about a minute) and is now linear; provider page parsing no longer queues in the worker pool that the dashboard reads from, and a thread switch interval of 0.5 ms keeps the page responsive while pages are parsed. With 150 channels and 40 queued parse jobs the dashboard now renders in about 0.3 s instead of tens of seconds.
- The Windows installer build contains its stream providers again. 3.0.0 packaged
  none of the provider plugins, so the installed app showed "No providers" and
  every search found nothing (#48). The release build now checks that the
  providers load, and a build without them logs an error saying so.
- The hand-mapped Inter Miami entry used ESPN team 10739, which is the Philadelphia Union; it now uses Inter Miami CF (20232) for its schedule and logo. ESPN soccer schedules are requested with fixtures so upcoming games are found.
- Jellyfin's ffmpeg is also found when Jellyfin is installed outside Program
  Files (for example `C:\Jellyfin\Server`): Jellyball reads the folder from the
  Jellyfin Server service. Third-party plugins in the installed app load from
  the data folder's `plugins\third_party`, which upgrades keep.
- Built-in providers that listed 0 events are repaired or now say why: TheTVApp reads the new home-page match list, StreamEast follows its new domain and event URLs, Footybite, 1Stream and MethStreams match their new event links, and a provider whose site blocks automated access, is a parked domain, is unreachable, or whose every stream is rejected is reported with that reason in the logs and provider health and is demoted by the circuit breaker instead of consuming search time.
- A channel whose source stalls no longer loops on "Retrying the same source": after the retry limit it fails over, and an exhausted channel is not put straight back on the source playback just gave up on because its playlist still answers. Playlists whose media sequence never advances (or whose segment URLs are re-signed on every request) are followed by segment identity instead of being judged stale, a playlist URL that answers a non-HLS page is reported as "playlist not HLS", and the health probe no longer passes an extensionless playlist endpoint on its HEAD content type alone (#48).
- Team channels no longer search IPTV-Org, which only lists 24/7 linear channels: the Packers' "gb" alias matched a snooker channel's region code (#48). Plugins can set `carries_team_events = False` for the same behaviour.

## [3.0.1] - 2026-11-05

### Added

- Logs tab: **Download diagnostics** builds `/api/diagnostics.zip` for a bug report:
  version, OS, ffmpeg and Jellyfin details, settings, provider health, live sessions
  and the end of the log, with API keys, webhook URLs, tokens and stream URLs removed.
- `PLAYBACK_ALLOW_CIDRS` limits who may fetch the playlist, the guide, streams and the
  signed relay (for example `192.168.1.0/24`); this machine is always allowed. Unset,
  nothing changes. Behind a reverse proxy, list it in `TRUSTED_PROXIES` so the real
  client address is checked: `X-Forwarded-For` is only read from a trusted proxy.
- Troubleshooting logs for production testing. At startup Jellyball writes one
  report of its environment (version, data folder, the ffmpeg it uses, whether
  Chromium is running, channel counts, the Jellyfin host and the enabled
  providers). Every tune-in logs how many stream candidates the channel had, how
  long it took to start and whether it fell back to No Signal and why; a channel
  that cannot play at all logs its state. Requests from Jellyfin for the
  playlist, guide and channel playlists are logged with status, duration and
  client, and failed or slow segment requests are logged. Each provider search
  logs its outcome, and a stream that a provider found but that failed
  verification logs the reason (for example "playlist http_403"). Failures carry
  their message again (URLs cut to the host). `JELLYBALL_LOG_LEVEL=DEBUG` adds
  tracebacks and one line per segment request.

### Changed

- Export/Import Configuration now covers Multi-View channels and the dashboard settings
  (Advanced Settings, provider domains, toggles, Jellyfin URL and task id), not just
  channels. Secrets are never exported or imported; 2.0 export files still import.

### Fixed

- A channel whose saved search terms included its bare ESPN team id (older
  catalogs stored, for example, "130" for Michigan) no longer matches unrelated
  listings such as "Sky Sports Premier League ID: 130". Number-only search terms
  are ignored.
- With no `ffmpeg` on PATH, Jellyball now uses Jellyfin's ffmpeg (or `%LOCALAPPDATA%
  fmpegin
  fmpeg.exe`) for remux ingest and the No Signal screen, as Multi-View already did. Before, a Windows install without ffmpeg on PATH could not play fMP4 or separate-audio sources at all.
- Running from source on Windows, the browser-based providers (DaddyLive, TheTVApp) now find Chromium where `python -m playwright install chromium` puts it. Jellyball used to look inside the Playwright package instead, so the browser never started and those providers returned no streams. A missing Chromium is now logged once with the command that fixes it, instead of a relaunch attempt on every search.

### Security

- FastAPI's `/docs`, `/redoc` and `/openapi.json` pages are no longer served to
  anyone who can reach the port. They are off by default; set
  `JELLYBALL_API_DOCS=1` to turn them on, behind the dashboard sign-in.
- Every log line now passes through a redaction filter: the Jellyfin API key,
  bot tokens, webhook URLs and passwords that Jellyball loads are replaced by
  `<redacted>`, as are token, key, signature and Authorization values in URLs and
  headers, including inside tracebacks.
- Every response now carries `X-Content-Type-Options: nosniff` and
  `Referrer-Policy: same-origin`; dashboard pages also get a Content-Security-Policy
  (no framing, no plugins, no `<base>` or cross-site form targets, scripts and
  requests only to Jellyball itself) and `X-Frame-Options: DENY`.

### Internal

- Running the test suite no longer writes into your real data directory. Under `python -m unittest`, Jellyball now uses a temporary data directory unless `JELLYBALL_DATA_DIR` is set, so test runs cannot add rows, settings or log lines to a live install.

## [3.0.0] - 2026-10-12

### Added

- Stream providers are now plugins: the 11 built-in scrapers live in
  `Jellyball/plugins/builtin/`, one module each with a manifest, loaded by a
  versioned SDK (`API_VERSION = 1`), and the Providers card shows each plugin's
  version and origin with a "Reload plugins" action for the new
  `plugins/third_party/` hot-load directory. Behavior of the built-ins is
  unchanged; third-party plugins run in-process and are trusted code.
- Stream candidates are now ranked by measured quality, not just provider priority. Verification reads each master playlist's variants (no extra requests) and the best stream wins: 1080p beats 720p beats unknown, with provider priority as the tiebreak. Channel cards show a quality badge (e.g. 1080p) on each candidate, and the /api/status snapshot carries the quality data for live updates.
- Added per-source ffmpeg remux ingest: fMP4/CMAF and demuxed-audio sources are
  remuxed (`-c copy`, no transcoding) to local MPEG-TS HLS and fed through the
  normal session pipeline, so discontinuity epochs, failover, alerts, and
  metrics behave exactly as for native TS sources. Falls back to `-c:a aac`
  transcode when the audio codec does not fit MPEG-TS; the dashboard Remux
  Ingest card tracks starts, transcodes, and failures by provider.

### Removed

- Retired the legacy passthrough proxy: fMP4 and separate-audio sources are now
  remuxed through ffmpeg into the normalizing session engine instead of being
  handed to a passthrough relay, and the chunk cache, prefetch, startup buffer,
  and `/substream.m3u8`, `/resource`, `/chunk*` routes are gone. SAMPLE-AES
  sources keep a minimal signed relay shim since ffmpeg cannot decrypt them.
  The `STREAM_CHUNK_CACHE_*`, `STREAM_STARTUP_BUFFER_SECONDS`, `PREFETCH_*`,
  `MAX_MANIFEST_BYTES`, `MAX_RESOURCE_BYTES`, `MAX_CACHEABLE_CHUNK_BYTES`,
  `LEGACY_RETRY_SECONDS`, and `INCOMPATIBLE_RETRY_SECONDS` env knobs are
  ignored (a startup warning lists any that are still set).

## [2.2.1] - 2026-10-07

### Fixed

- Fixed the ESPN channel sometimes tuning the Brazilian "ESPN 4" feed from the IPTV-Org playlist: bare "espn" searches no longer match numbered regional variants ("ESPN 3", "ESPN 4") or "ESPN Deportes".
- DaddyLive domain failover now ships with built-in mirror domains (dlhd.st, dlhd.so, dlive.sx, daddylive.app), so a dead default domain is retried automatically instead of failing until mirrors are configured by hand. TheTVApp's default domain was updated to thetvapp.st (the old thetvapp67.com now redirects there), and repeated Cloudflare-bypass warnings are throttled to one per page every 15 minutes.
- The dashboard tab bar now scales with the screen: tab buttons shrink at narrower widths, the active tab scrolls into view, and a fade edge hints when more tabs are a scroll away (e.g. the Logs tab).

## [2.2.0] - 2026-10-06

### Added

- Channel cards now show what is actually on: current and next programme titles from the guide data, live-updated by the dashboard's status poller. Dashboard usability pass: keyboard shortcuts (`/` focuses the channel filter, `1-6` switch tabs, `t` cycles the theme, `?` shows a cheatsheet), filter text and scroll position survive page reloads, the tab bar has proper tab semantics with arrow-key navigation, a recent-alerts history card on the Alerts tab, "no matches" empty states for the channel/catalog filters, parallel Performance tab loading, a visible date-picker icon in dark themes, readable control text in the Arctic theme, the bulk provider-override list now follows the real provider list, and the duplicated M3U/EPG URL card is gone.
- Legacy playback failures now drive failover: 502s and stalls on the legacy passthrough proxy feed the same failure hooks as session playback, so a dying legacy source fails over in seconds instead of waiting for the probe cycle, and a session parked in legacy state leaves the passthrough as soon as failover picks a session-compatible candidate. Also: the cold-start candidate race can no longer 500 a tune-in (it falls back to No Signal), tune-in latency plus cold-start race win rate and placeholder-fallback counters are exposed on /metrics, the No-Signal placeholder's health is queryable for dashboard badging, media sequence numbers survive restarts via a persisted high-water mark, and Multi-View spawns on a member quorum instead of waiting the full warm-up timeout for the slowest member.
- Ops hardening quick wins. `/healthz` stays the lightweight liveness probe and a new
  unauthenticated `/readyz` endpoint reports database writability, disk space, and ffmpeg
  availability, returning 503 when a critical check fails so orchestrators stop routing
  traffic. Expensive endpoints (`/api/test-stream`, `/rescrape/*`, `/api/import-config`)
  and the `/stream/*` segment path are now rate-limited per client IP as blast-radius
  control. The Docker Compose service sets memory/CPU limits, drops all Linux capabilities,
  and runs the root filesystem read-only with tmpfs for its scratch dirs. The opt-in
  update check now cross-verifies the reported tag against the canonical GitHub Releases
  API before showing the banner, and only accepts release links under this repo's tag
  pages. The Linux install guide and README document the back-up-this-one-directory
  disaster-recovery story for `JELLYBALL_DATA_DIR`.
- Provider reliability: automatic domain failover and self-healing. When a provider's circuit breaker opens after repeated failures, its configured mirror domains (PROVIDER_MIRROR_DOMAINS) are probed automatically in the background; the first working mirror is suggested on the dashboard with one-click Apply, or applied immediately with PROVIDER_DOMAIN_AUTOSWITCH=1. The provider card also gains a "Retry now" button that clears the breaker and runs a test search at once. ESPN team-schedule lookups are now cached for 20 minutes, the merged team catalog is persisted to the database so restarts during an ESPN outage keep college coverage, and a nightly self-test dry-runs every provider and sends one digest of the degraded ones.
- Credential settings (Jellyfin API key, Telegram bot token, Discord webhook URL) are now AES-encrypted at rest in the database, with the key kept in `settings-encryption.key` (0600) in the data directory; existing plaintext values migrate transparently on first read. The dashboard can now serve HTTPS via a self-signed certificate (`JELLYBALL_TLS=1`), the auto-generated dashboard password is 32 characters instead of 16, and both the dashboard password and the relay signing key can be rotated from the dashboard's Alerts tab.
- Guided first-run setup wizard: a 3-step flow at `/setup` (connect Jellyfin with an inline connection test, pick teams from the catalog, copy the M3U/EPG endpoint URLs with a Jellyfin refresh check). The dashboard now shows a setup banner until channels exist and Jellyfin is connected.

### Security

- Harden CodeQL findings: avoid hashing dashboard passwords for the auth
  cache, validate Multi-View channel ids and HLS segment names before
  filesystem joins, and stop probing sockets on all interfaces by default.

## [2.1.3] - 2026-10-06

### Added

- New "Crystal Trophy" brand identity: a faceted crystal football with a crystal-cut "jellyball" wordmark on deep navy, replacing the old logo everywhere (README header, app/tray icon, No-Signal placeholder). The dashboard now serves a real favicon (ICO + 32px PNG + 180px Apple touch icon) through a new /assets static route, and Jellyball/create_brand_assets.py regenerates every asset deterministically from the committed jellyball-logo.jpg master (square icon is a content-aware crop of the football).

## [2.1.2] - 2026-10-05

### Added

- Three selectable dashboard themes replace the old dark/light toggle: Midnight Broadcast (dark, glassy sports-network glow with pulsing live indicators), Arctic Minimal (light, airy and ultra-clean), and Mission Control (dense dark ops console with monospace data readouts). Pick one in Settings or cycle them with the header button; the choice is remembered per device, and old dark/light settings migrate automatically.
- New PUBLIC_BASE_URL setting overrides the base URL handed out in the M3U playlist and dashboard links (for when Jellyfin runs on another host but the M3U is fetched via localhost), and the dashboard now warns when the M3U was recently served with a loopback-only address.

### Fixed

- Cold-start tune-in no longer waits out a dead first candidate: unstarted sessions now fail over after a single failure (instead of three), and the top three candidates' playlists are fetched in parallel with the first healthy one winning, instead of purely serial failover. Steady-state (already playing) failover behavior is unchanged.
- Jellyfin tune-in reliability: the No-Signal placeholder now starts immediately at tune time (when ffmpeg is available) so Jellyfin's ffmpeg always receives a playable playlist on first open instead of a 503 after a 20s wait; the startup budget is raised from 20s to 45s, and a 503 is only answered when the session is genuinely exhausted with no placeholder available. The real stream takes over through the normal discontinuity machinery when ready.
- Upstream media fetches now send the provider session cookies captured by the Playwright scraper, so CDN/WAF checks that the real browser passed no longer 403 the server-side playlist and segment requests.
- On cold start, a 401/403 (expired CDN token) now fails over to the next candidate immediately instead of only scheduling a background rescrape; the rescrape still runs as a backstop.

### Internal

- Session playlist fetch failures now log the upstream HTTP status code (throttled), so all-403 situations are diagnosable from the log instead of only counted.

## [2.1.0] - 2026-10-04

### Added

- **Automatic database backup before a schema migration.** When an upgrade
  has to change the database layout, Jellyball first copies the database to
  `sports_proxy.db.bak-<version>` next to it (the newest three copies are
  kept; a brand-new install makes none). The README's troubleshooting section
  explains how to roll back with a copy.
- Docker image on GHCR: Tagged releases publish `ghcr.io/darthbitbeard/jellyball` (linux/amd64, with build provenance and an SBOM; pre-releases get only their exact tag). `docker-compose.yml` now pulls that image by default, declares a healthcheck, and still builds locally with `docker compose build`. Set `JELLYBALL_IMAGE` to pin a version.
- Documentation: New `docs/` guides: ARCHITECTURE, PROVIDERS, JELLYFIN (including Jellyfin 12 notes and a client compatibility table, all clients still unverified), TROUBLESHOOTING, DOCKER (GPU, reverse proxy and TLS) and UPGRADING (backups and rollback).
- Checksums for every release: The release now includes a `SHA256SUMS` file for the installer (written by `build-installer.ps1` after signing, in `sha256sum` format).
- Installer switches for unattended installs: `JellyballSetup-<version>.exe /VERYSILENT` now accepts `/PORT=`, `/USER=`, `/LAN=1|0` and `/DATADIR="D:\Folder"` (the data folder, handed to the service as its own `JELLYBALL_DATA_DIR`). Invalid values stop the install with a message. There is no password switch on purpose: a silent install without one lets Jellyball generate a password on first start in `dashboard-password.txt` in the data folder, and the installer log (`/LOG=`) names that file, never the password.
- Count fallbacks to the legacy proxy by reason (fMP4, SAMPLE-AES, separate audio) and provider, in /metrics and on the Performance tab.
- Linux systemd service: `deploy/linux/` has a `jellyball.service` unit and an install guide for running Jellyball without Docker.
- Live Sessions panel on the Performance tab: per-channel bitrate, p95 latency, edge age, memory and failovers with sparklines, plus provider breaker state.
- Preferred audio language: choose which audio track to use when a source carries several (Playback tab); the default is unchanged.
- Provider silent alerts: a notification when a provider's index page lists no events for hours, its circuit breaker opens, or it has not succeeded in five days (at most one per provider and reason every six hours).
- Provider Status card on the Performance tab: last success, index events, circuit breaker state, a Test button that runs one dry-run search, and per-provider enable/disable and priority.

### Changed

- Provider searches now record what actually happened (ok, empty, timeout or error), an error class, and how many events the provider's index page listed, so a site that silently stopped working is visible. History is kept for 14 days instead of 7.

### Fixed

- The Performance tab now refreshes when you switch to it, not only when the page was loaded on it.
- The Provider Health Leaderboard no longer shows 0% for every provider: failovers are charged to the provider that failed (the event also names the successor) and the rate is the 24-hour search success rate.
- The per-channel Test button now probes the channel's streams (playlist and a segment) instead of reporting the in-memory health flag.

### Security

- **Dependency refresh closes every published advisory.** `pip-audit` reported
  24 advisories in three pinned packages: Starlette (5, fixed in 1.3.1),
  Pillow (18, fixed in 12.3.0) and python-dotenv (1). Starlette moves from
  0.52.1 to 1.7.0, which brings FastAPI 0.128.8 to 0.142.2 and uvicorn
  0.52.4 to 0.54.0; Pillow is now 12.3.0 and python-dotenv 1.2.4. Also
  refreshed: cryptography 50.0.2, beautifulsoup4 4.15.0, tzdata 2026.4.
  Playwright moves to 1.63.0 and PyInstaller to 6.22.3, keeping the bundled
  Chromium build. No configuration or URL changes.

### Internal

- A 2.0.0 compatibility test suite freezes channel ids, `tvg-id`s, the exact
  M3U playlist, XMLTV channel ids, the public routes and database upgrades, so
  refactors cannot silently break an existing Jellyfin setup. CI also gained
  non-required coverage, mypy, Python 3.13 and `pip-audit` jobs.
- A tag push now runs the unit tests, linters and type check before building; publishes the installer, `SHA256SUMS` and the Docker image; takes the release notes from the matching CHANGELOG.md section; and marks tags containing a hyphen (for example `v2.1.0-beta.1`) as pre-releases.

## [2.0.1] - 2026-10-02

A small Jellyfin 12 compatibility fix for the automatic guide refresh, plus
documentation corrections. Nothing in the streaming path changed, and no
configuration, URL or database change is needed to upgrade.

### Fixed

- **Automatic guide refresh on Jellyfin 12.** Jellyfin 12 deprecated the
  legacy `X-Emby-Token` header that Jellyball used to authenticate its
  "Refresh Guide" call, and a rejected call failed silently. Jellyball now
  sends `Authorization: MediaBrowser Token="…"` first, falls back to the
  legacy header, and remembers which one works, so it runs on Jellyfin 10.11
  and 12.x.
- A stale saved "Refresh Guide" task ID (for example after Jellyfin was
  reinstalled) is rediscovered once automatically instead of failing forever.
- Documentation that did not match the product: the dashboard-auth note now
  lists the FastAPI `/docs`, `/redoc` and `/openapi.json` pages, which are
  unauthenticated; the bandwidth cap is per session, not per client; removed
  mentions of Jellyfin "event-time lookups", a manual-add control and a
  test-alert button that the dashboard does not have; documented
  `TRUST_X_FORWARDED_HOST`; and corrected the Docker note that the generated
  dashboard password is printed to the logs (it is only written to
  `dashboard-password.txt`).

### Added

- **Visible Jellyfin status.** The Alerts & Integrations tab shows the Jellyfin
  version and the outcome of the last guide refresh (OK, or why it failed:
  server unreachable, API key rejected, or no "Refresh Guide" task). A failing
  refresh also flags the Jellyfin badge in the dashboard header, and "Test
  Jellyfin Connection" now names the step that failed. `/api/version` reports
  the same data under `jellyfin`. A failure is logged once with its HTTP
  status (repeats at most hourly) and never includes the API key.

### Changed

- Outbound Jellyfin and webhook requests identify as `Jellyball/<version>`.
- The OpenAPI title is "Jellyball" (it was an internal codename).
- The 2.0.0 entry below now also lists the post-release-candidate hardening
  that the `v2.0.0` tag already contained, and carries the actual release
  date.

## [2.0.0] - 2026-09-30

Jellyball 2.0.0 is a stability and packaging release. The streaming core was
rebuilt around per-channel sessions with a real TS normalizer so failovers no
longer freeze Jellyfin playback, the dashboard gained a proper Advanced
Settings registry and observability endpoints, and Jellyball now ships as a
signed-optional Windows service installer with a supported Docker image.

### Added

- **Windows service installer.** `JellyballSetup-<version>.exe` (Inno Setup)
  installs Jellyball as a Windows service (`NT SERVICE\Jellyball`, delayed
  auto-start, restarts itself on crash), asks for a port and dashboard
  sign-in on first install, locks down the data directory's permissions, and
  optionally opens a local-subnet firewall rule. A "Jellyball Dashboard"
  Start Menu shortcut is added. See "Upgrading from 1.x" below for what an
  upgrade preserves.
- **Seamless failover.** Each channel is now a persistent `ChannelSession`
  that owns its own monotonic HLS sequence numbers and stitches source
  switches together with `#EXT-X-DISCONTINUITY` markers instead of handing
  Jellyfin's ffmpeg a broken stream. A new TS normalizer rewrites PIDs,
  PAT/PMT, and PTS/DTS/PCR per segment so playback continues through a
  failover instead of stalling.
- **Multi-View.** Composite 2 (side-by-side) or 4 (2x2 grid) existing
  channels into one server-side ffmpeg-encoded feed, created from the
  dashboard's Channels tab. Each member's audio is exposed as its own
  Jellyfin channel (`/multiview/{id}/audio-N.m3u8`) so viewers can switch
  commentary from Jellyfin's audio track picker without restarting the
  encode. Hardware encoding (NVENC or Quick Sync) is used when available and
  falls back to software (libx264) automatically, including a temporary
  fallback after an NVENC failure that retries hardware again later. Members
  that are slow to start, or removed, are backfilled from a placeholder feed
  instead of stalling the whole grid.
- **Observability.** `/api/sessions` reports each channel's recent bitrate,
  segment latency (avg/p95), edge age, uptime, provider, codec, and
  placeholder/exhausted state and failover history. `/metrics` serves the
  same numbers in Prometheus text format (behind dashboard auth).
  `/api/status` gains `watching`, `on_placeholder`, and `failover_count`.
- **Advanced Settings.** The old "Playback Settings" sliders were replaced by
  a registry of about 30 health/failover, scraping, session, Multi-View and
  legacy-proxy tunables, each editable live from the dashboard's Settings
  tab (env var sets the default; a saved override applies immediately,
  including to already-running channel sessions where relevant).
- **Provider Domains.** The dashboard's Alerts & Integrations tab gained a
  "Provider Domains" card and `POST /settings/providers` so aggregator base
  URLs can be changed live, without restarting Jellyball, when a provider's
  domain moves.
- **Off-season toggle.** A Settings-tab toggle keeps a team's channel listed
  in the M3U/guide during its off-season with an "Off-season (resumes
  &lt;date&gt;)" guide entry, instead of removing it (default: removed, as
  before).
- **Opt-in update check.** A Settings toggle (default off) checks GitHub
  Releases twice a day and shows a dashboard banner when a newer release
  exists; `/api/version` reports it too.
- **Signed relay URLs.** The legacy `/chunk`, `/resource`, and
  `/substream.m3u8` routes now only serve HMAC-signed URLs that Jellyball
  itself wrote into a rewritten playlist — they no longer act as an open
  fetch relay for arbitrary URLs.
- **Dashboard password enforcement.** Binding to anything other than
  loopback now requires a dashboard password. If `DASHBOARD_PASSWORD` isn't
  set, Jellyball generates one on first start and stores it in
  `dashboard-password.txt` in the data directory.
- **CSRF protection.** A pure-ASGI middleware rejects cross-site
  POST/PUT/PATCH/DELETE requests to the dashboard by checking the browser's
  `Origin`/`Referer` against the request's `Host`.
- **SQLite schema migrations.** A `schema_migrations` table replaces the old
  ad-hoc `ALTER TABLE` loop; new indexes were added on `teams(catalog_key)`
  and `teams(is_favorite)`.
- **Alert retries.** Discord/Telegram webhook delivery now retries up to
  twice (honoring `Retry-After`) on network errors, 5xx, or 429 responses.
- **Optional code signing** for the installer build, via a traditional
  code-signing certificate (`SIGN_CERT_THUMBPRINT`) or Azure Trusted Signing
  (`AZURE_SIGNING_DLIB` / `AZURE_SIGNING_METADATA`, `SIGN_TIMESTAMP_URL`).
  Unconfigured by default; unsigned builds work exactly as before.
- **CI.** Unit tests and lint run on Windows and Linux for every push/PR to
  `master`/`release-*`; a separate release workflow builds and (optionally)
  signs the installer and attaches it to tagged GitHub releases.
- Extendable non-English channel filter (`EXTRA_NON_ENGLISH_MARKERS`).
- Per-provider aggregator base-URL overrides stored in the database, with
  the environment variable as the fallback default.

### Changed

- **Per-channel stream URLs are now `/stream/{id}.m3u8`** (an HLS media
  playlist served by the new session engine), not the old `.ts` chunk proxy
  route. The main M3U/XMLTV endpoint URLs (`/playlist.m3u`, `/epg.xml`)
  are unchanged.
- **Multi-View prefers Jellyfin's own ffmpeg** when Jellyfin is installed on
  the same machine, since it's built against the driver Jellyfin already
  transcodes with; resolution order is `MULTIVIEW_FFMPEG_PATH` →
  `FFMPEG_PATH` → Jellyfin's ffmpeg → the bundled binary.
  Multi-View audio-channel URLs changed from
  `/multiview/{id}/audio/{n}.m3u8` to `/multiview/{id}/audio-{n}.m3u8` so
  Jellyfin's M3U parser can't mistake the trailing number for a channel
  number. The old form is kept as a deprecated alias.
- **Multi-View guide data** now reflects each pane's real per-member
  schedule (with a merged, capped set of intervals) instead of one flat
  block for the whole grid.
- Failover no longer adds playback latency: only the actual outage gap is
  appended on a mid-playback source switch, instead of a fixed few seconds
  every time.
- Health probes now detect a frozen (non-advancing) playlist, not just an
  unreachable one, and carry per-candidate state across probes.
- Exhausted channels (all sources failed) now recover automatically: every
  20 seconds all candidates are re-probed and the channel snaps back to the
  first one that answers, instead of staying on "No Signal" until the next
  scheduled rescrape.
- Rescrapes merge new candidates into the existing list instead of
  replacing it, so a healthy active source and standby health history
  survive a rescrape.
- Team matching: same-market identity conflicts (e.g. NY Yankees vs. Mets,
  Chicago Bears vs. Cubs) are now derived from the team catalog instead of
  three hand-listed special cases, closing several near-miss collisions.
- The Athletics' canonical display name changed from "Oakland Athletics" to
  "Athletics" (their current ESPN display name); old aliases still resolve
  and the catalog's persisted team ID is unchanged.
- Docker image is pinned to `python:3.12-slim-bookworm`, runs as a
  non-root user, and adds an `HEALTHCHECK` against `/healthz`.
- `DEFAULT_USER_AGENT`'s bundled fallback Chrome version was bumped to
  match the pinned Playwright browser build (override with
  `JELLYBALL_USER_AGENT`).
- `/metrics` exports failover-reason counters, deferred-failover counts,
  emergency-rescrape totals/duration, provider circuit-breaker state, Playwright
  page usage, and aggregate session memory.
- `stream_state` entries are typed via `ChannelState` / `new_channel_state()`.
- Release workflow signing env vars match `build-installer.ps1`
  (`AZURE_SIGNING_DLIB` / `AZURE_SIGNING_METADATA`).
- CI runs e2e tool wrappers (Windows) and a Docker compose health smoke (Ubuntu).

### Fixed

- A failover mid-playback used to freeze the Jellyfin player; sessions now
  signal discontinuities correctly and ffmpeg's HLS demuxer keeps decoding.
- `/chunk` no longer leaks its single-flight cache key or upstream
  connection when the client disconnects mid-body or any exception occurs.
- Startup warm-up now fetches the live edge of a stream instead of the
  oldest (often already-expired) segments.
- Segment-name regexes accept 6+ digit sequence numbers (the placeholder
  channel used to 404 after roughly 4.6 days of uptime).
- Passlib's bcrypt shim (broken under bcrypt 5.x) was replaced with direct
  bcrypt verification and a byte-safe, constant-time compare.
- Dashboard-rendered dynamic values are now escaped before being written via
  `innerHTML`, closing a stored-XSS-shaped path through hostile channel
  names.
- Multiple duplicate-canonical-key bugs in the team catalog (Texas A&M
  Aggies, UCF Knights) that made those teams permanently unmatchable by
  some of their own search terms.
- Installer: ACL reset on upgrade no longer strips existing files'
  inherited permissions without granting new ones (this had crashed the
  service after an upgrade, locked out of its own database and log).
- Installer: ACLs are now applied only after the Windows service account
  exists, so they can actually resolve `NT SERVICE\Jellyball`.
- Cached DB connections are now closed on shutdown (thread/DB-path scoped
  reuse, reconnecting on `sqlite3.ProgrammingError`/`OperationalError`).
- A DNS-only-private redirect target is now rejected by the live-stream
  health probe (SSRF hardening), not just the initial URL.
- HLS sessions no longer advance `last_useq` on failed segment downloads, so a
  transient CDN blip is retried on the next poll instead of permanently skipped.
- Failover and emergency-rescrape candidate mutations are serialized on the
  per-team state lock, closing races between `request_failover` and partial
  scrape installs.
- On `playlist forbidden`, same-host / same-provider standbys are no longer
  burned before a token refresh rescrape lands.

### Security

- Dashboard auth is now enforced based on bind address: a network bind
  (Docker's `0.0.0.0`, a LAN address) without `DASHBOARD_PASSWORD` gets a
  generated password instead of silently running open.
- Open (loopback, no password) mode still requires a loopback `Host` header,
  closing a DNS-rebinding path to the otherwise-open local dashboard.
- Failed dashboard logins are rate-limited per client.
- Secrets (API keys, webhook URLs) use masked inputs in the dashboard: a
  blank field keeps the existing value, a checkbox is required to clear it.
  Changing the Jellyfin host requires re-entering the API key.
- `/api/import-config` now runs imported teams through the same add-team
  sanitizer and logo-URL validation as the UI path.
- M3U/XMLTV output strips control characters and quote-escapes XML
  attributes; the `Host` header used to build handed-out URLs is validated.
- Legacy relay routes (`/chunk`, `/resource`, `/substream.m3u8`) only serve
  HMAC-signed URLs now (see "Added" above).
- Redirect hops and nested playlist/segment URL resolution in the live
  probe now use the DNS-checking URL validator, not the sync-only one.
- CSRF Origin checks ignore `X-Forwarded-Host` unless `TRUST_X_FORWARDED_HOST=1`.
- Generated `dashboard-password.txt` and `relay-signing.key` are written with
  mode `0600`; the generated dashboard password is no longer logged in plaintext.

### Removed

- The dead `/placeholder/*` routes (the legacy path now redirects to the
  placeholder session instead).
- `is_fuzzy_match`, `_record_playback_event_sync`, `get_stability_metrics`,
  and the `/api/playback-settings` route (superseded by Advanced Settings).
- `_diagnose_always_live.py` (a stale diagnostic script; the README no
  longer references it).
- The dashboard's old "Playback Settings" sliders (see Advanced Settings
  above — saved slider values are carried over as the equivalent Advanced
  Settings override).
- Dead `FuzzFallback` / unused `fuzz` import and `safe_get_content` from
  `scrapers.py`; unused `CACHE_TTL_SECONDS` from `legacy_proxy.py`.

### Deprecated

- `/multiview/{id}/audio/{n}.m3u8` (old Multi-View per-audio URL form) —
  use `/multiview/{id}/audio-{n}.m3u8`. The old form is kept working until
  you refresh Jellyfin's guide data, and may be removed in a future release.

---

## Upgrading from 1.x

- **M3U stream URLs changed.** Per-channel stream URLs are now
  `/stream/{id}.m3u8` instead of the old chunk-proxy form. Refresh
  Jellyfin's M3U tuner (**Dashboard → Live TV → Tuner Devices → ⋮ → Refresh
  Guide Data**, or remove and re-add the tuner) after upgrading so it picks
  up the new URLs. The playlist and guide endpoints themselves
  (`/playlist.m3u`, `/epg.xml`) did not move.
- **Multi-View per-audio channel URLs changed** from
  `/multiview/{id}/audio/{n}.m3u8` to `/multiview/{id}/audio-{n}.m3u8` (so
  Jellyfin can't mistake the audio index for a channel number). The old
  alias still works but is deprecated — refresh the guide to pick up the
  new URLs.
- **A dashboard password is now required when listening beyond
  localhost.** If you bind to a network address (`JELLYBALL_HOST=0.0.0.0`,
  a Docker deployment, or a LAN IP) without `DASHBOARD_PASSWORD` set,
  Jellyball generates a random password on first start and writes it to
  `dashboard-password.txt` in the data directory. Set `DASHBOARD_PASSWORD`
  explicitly to choose your own.
- **Playback Settings → Advanced Settings.** The old dashboard sliders were
  replaced by the Advanced Settings registry on the Settings tab. Any
  slider values you had saved carry over automatically as the equivalent
  Advanced Settings overrides — no action needed.
- **`/placeholder/*` routes were removed.** Nothing else references them;
  if you had a bookmark or external tool pointed at one directly, point it
  at the current placeholder/`No Signal` behavior instead (it's served
  automatically wherever a channel has no live source).
- **Legacy relay URLs are now signed.** `/chunk`, `/resource`, and
  `/substream.m3u8` only accept HMAC-signed URLs that Jellyball itself
  generates in the M3U/HLS rewriting path. You don't need to do anything —
  existing Jellyfin tuners regenerate these URLs on their own — but an
  external tool that constructed one of these URLs by hand will need to
  fetch it from Jellyball's own output instead.
- **The installer keeps your `.env` and database on upgrade.** Running a new
  `JellyballSetup-<version>.exe` over an existing install does not touch
  `%ProgramData%\Jellyball\.env` or the SQLite database; the configuration
  wizard page is skipped entirely when a `.env` already exists. Uninstalling
  still asks (default: No) before deleting `%ProgramData%\Jellyball`.
- **Data directory locations are unchanged:**
  - Windows service: `%ProgramData%\Jellyball`
  - Windows tray app (no service installed): `%LOCALAPPDATA%\Jellyball`
  - Docker: whatever host path you mount at `/app/data` (`JELLYBALL_DATA_DIR`)
  - Linux/source: `$XDG_DATA_HOME/Jellyball` or `~/.local/share/Jellyball`

  `JELLYBALL_DATA_DIR` overrides all of the above if set.
