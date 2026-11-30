"""Public seminar subscriptions and individual Google Calendar links."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from seminar_sheet import TIMEZONE

SITE_URL = "https://up-economics-research-center.github.io"
CALENDAR_NAMES = {
    "en": "Seminars — UP Economics Research Center",
    "es": "Seminarios — UP Economics Research Center",
}


def subscription_path(language: str) -> str:
    return "/es/seminars.ics" if language == "es" else "/seminars.ics"


def utc_stamp(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def seminar_url(identifier: str, language: str) -> str:
    prefix = "/es" if language == "es" else ""
    return f"{SITE_URL}{prefix}/seminars.html#{identifier}"


def seminar_text(item: dict, field: str, language: str):
    other = "en" if language == "es" else "es"
    return (item.get(field + "_" + language), language) if item.get(field + "_" + language) else (item.get(field + "_" + other, ""), other)


def calendar_event(day: str, item: dict, language: str):
    # Never turn an unconfirmed time into midnight or guess an ending.
    if not item.get("time") or not item.get("duration"):
        return None
    local_start = datetime.fromisoformat(day + "T" + item["time"]).replace(tzinfo=ZoneInfo(TIMEZONE))
    start = local_start.astimezone(timezone.utc)
    end = start + timedelta(minutes=item["duration"])
    title = seminar_text(item, "title", language)[0] or item.get("speaker", "")
    labels = (
        {"speaker": "Ponente", "institution": "Institución", "online_url": "Acceso en línea",
         "rsvp_url": "Inscripción", "material_url": "Material"}
        if language == "es" else
        {"speaker": "Speaker", "institution": "Institution", "online_url": "Join online",
         "rsvp_url": "Registration", "material_url": "Material"}
    )
    details = [f'{label}: {item[key]}' for key, label in labels.items() if item.get(key)]
    for field in ("description", "details"):
        value = seminar_text(item, field, language)[0]
        if value:
            details.append(value)
    return {
        "id": item["id"],
        "title": title,
        "start": utc_stamp(start),
        "end": utc_stamp(end),
        "location": " · ".join(item[key] for key in ("location", "campus") if item.get(key)),
        "description": "\n\n".join(details),
        "url": seminar_url(item["id"], language),
    }


def google_calendar_url(event: dict, language: str) -> str:
    note = (
        "Esta copia no se actualiza automáticamente. Consulta los cambios en:"
        if language == "es" else
        "This copy does not update automatically. Check for changes at:"
    )
    return "https://calendar.google.com/calendar/render?" + urlencode({
        "action": "TEMPLATE",
        "text": event["title"],
        "dates": event["start"] + "/" + event["end"],
        "ctz": TIMEZONE,
        "details": "\n\n".join(filter(None, (event["description"], note, event["url"]))),
        "location": event["location"],
    })


def cms_calendar_event(item: dict, language: str):
    # Legacy records can have a date only. The CMS has no end-time field.
    if len(item["date"]) <= 10:
        return None
    try:
        start = datetime.fromisoformat(item["date"])
        if start.tzinfo is None:
            start = start.replace(tzinfo=ZoneInfo(item["timezone"]))
    except (ValueError, ZoneInfoNotFoundError):
        return None
    speaker_label = "Ponente" if language == "es" else "Speaker"
    description = (seminar_text(item, "description", language)[0] or item["description"])
    details = (f'{speaker_label}: {item["speaker"]}', description, item.get("event_url"))
    return {
        "id": "cms-" + item["slug"],
        "title": seminar_text(item, "title", language)[0] or item["title"],
        "start": utc_stamp(start),
        "location": item["location"],
        "description": "\n\n".join(filter(None, details)),
        "url": seminar_url(item["slug"], language),
    }


def ical_text(value: str) -> str:
    value = value.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    value = "".join(char for char in value if char == "\n" or (ord(char) >= 32 and char != "\x7f"))
    return value.replace("\\", "\\\\").replace("\n", "\\n").replace(";", "\\;").replace(",", "\\,")


def fold_ical_line(line: str) -> str:
    """Keep physical lines within 75 UTF-8 octets without splitting characters."""
    folded = []
    current = ""
    size = 0
    for char in line:
        width = len(char.encode("utf-8"))
        if size + width > 75:
            folded.append(current)
            current, size = " ", 1
        current += char
        size += width
    folded.append(current)
    return "\r\n".join(folded)


def ical_calendar(events: list[dict], language: str, stamp: str) -> bytes:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//UP Economics Research Center//Seminars//EN",
        "CALSCALE:GREGORIAN",
        "X-WR-CALNAME:" + ical_text(CALENDAR_NAMES[language]),
    ]
    for event in events:
        description = "\n\n".join(filter(None, (event["description"], event["url"])))
        lines.extend((
            "BEGIN:VEVENT",
            f'UID:{event["id"]}@up-economics-research-center.github.io',
            "DTSTAMP:" + stamp,
            "DTSTART:" + event["start"],
            "SUMMARY:" + ical_text(event["title"]),
            "DESCRIPTION:" + ical_text(description),
            "URL:" + event["url"],
        ))
        if event.get("end"):
            lines.append("DTEND:" + event["end"])
        if event["location"]:
            lines.append("LOCATION:" + ical_text(event["location"]))
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return ("\r\n".join(map(fold_ical_line, lines)) + "\r\n").encode("utf-8")


def write_subscription_calendars(site, feed: dict, cms_seminars: list[dict]) -> None:
    stamp = utc_stamp(datetime.now(timezone.utc))
    for language in CALENDAR_NAMES:
        events = []
        for session in feed["sessions"]:
            for item in session["presentations"]:
                event = calendar_event(session["date"], item, language)
                if event:
                    events.append(event)
        for item in cms_seminars:
            event = cms_calendar_event(item, language)
            if event:
                events.append(event)
        events.sort(key=lambda event: (event["start"], event["id"]))
        path = site / subscription_path(language).lstrip("/")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(ical_calendar(events, language, stamp))
