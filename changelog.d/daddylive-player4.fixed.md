DaddyLive finds streams again. Since December 2026 its default player (and
the "hub" and "watch" players) answer the playlist only after a Cloudflare
Turnstile check; Jellyball now tries the watch page's Player 4 first, which
embeds another host's player without one, and the default player after it
(`DADDYLIVE_PLAYERS`, default `player,stream`).
