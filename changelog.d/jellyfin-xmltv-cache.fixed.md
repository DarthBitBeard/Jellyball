New channels and games no longer stay empty in Jellyfin's guide for up to a
day. Jellyfin keeps the downloaded XMLTV file for an hour and a guide refresh
inside that hour re-reads the old file, so after each refresh Jellyball now
refreshes once more when that hour is over (`JELLYFIN_XMLTV_FOLLOW_UP_SECONDS`,
default 3720, `0` turns it off).
