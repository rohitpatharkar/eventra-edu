"""
events.py - Event CRUD operations and event lifecycle management
for Eventra (DIMR College)
"""

from datetime import datetime, date
from database import fetch_all, fetch_one, execute_query


def create_event(
    title: str,
    description: str,
    event_date: str,
    event_time: str,
    venue: str,
    club: str,
    category: str,
    capacity: int,
    status: str = "upcoming",
    created_by: int = None
) -> tuple[bool, str, int]:
    """
    Create a new event in the database.
    Returns (success: bool, message: str, event_id: int)
    """
    if not title or not event_date or not event_time or not venue:
        return False, "Title, Date, Time, and Venue are required.", 0

    if capacity <= 0:
        return False, "Capacity must be greater than 0.", 0

    valid_categories = ["technical", "cultural", "workshop", "sports"]
    if category.lower() not in valid_categories:
        return False, f"Category must be one of {valid_categories}.", 0

    valid_statuses = ["upcoming", "ongoing", "completed"]
    if status.lower() not in valid_statuses:
        return False, f"Status must be one of {valid_statuses}.", 0

    try:
        event_id = execute_query("""
            INSERT INTO events (title, description, date, time, venue, club, category, capacity, status, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            title.strip(),
            description.strip() if description else "",
            str(event_date),
            str(event_time),
            venue.strip(),
            club.strip() if club else "General",
            category.lower(),
            int(capacity),
            status.lower(),
            created_by
        ))
        return True, "Event created successfully!", event_id
    except Exception as e:
        return False, f"Failed to create event: {str(e)}", 0


def update_event(
    event_id: int,
    title: str,
    description: str,
    event_date: str,
    event_time: str,
    venue: str,
    club: str,
    category: str,
    capacity: int,
    status: str
) -> tuple[bool, str]:
    """
    Update an existing event.
    Returns (success: bool, message: str)
    """
    if not title or not event_date or not venue:
        return False, "Title, Date, and Venue are required."

    if capacity <= 0:
        return False, "Capacity must be greater than 0."

    try:
        execute_query("""
            UPDATE events
            SET title = ?, description = ?, date = ?, time = ?, venue = ?, club = ?, category = ?, capacity = ?, status = ?
            WHERE id = ?;
        """, (
            title.strip(),
            description.strip(),
            str(event_date),
            str(event_time),
            venue.strip(),
            club.strip(),
            category.lower(),
            int(capacity),
            status.lower(),
            event_id
        ))
        return True, "Event updated successfully."
    except Exception as e:
        return False, f"Failed to update event: {str(e)}"


def delete_event(event_id: int) -> tuple[bool, str]:
    """
    Delete an event by ID. Cascade deletion removes registrations, attendance, and certificates.
    """
    try:
        # Check existence
        existing = fetch_one("SELECT id, title FROM events WHERE id = ?", (event_id,))
        if not existing:
            return False, "Event does not exist."

        execute_query("DELETE FROM events WHERE id = ?", (event_id,))
        return True, f"Event '{existing['title']}' deleted successfully."
    except Exception as e:
        return False, f"Failed to delete event: {str(e)}"


def get_event_by_id(event_id: int) -> dict:
    """Retrieve single event record along with organizer name and registration stats."""
    sql = """
        SELECT e.*, u.name as organizer_name,
               (SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.id) as registered_count,
               (SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.id AND r.status = 'attended') as attended_count
        FROM events e
        LEFT JOIN users u ON e.created_by = u.id
        WHERE e.id = ?;
    """
    return fetch_one(sql, (event_id,))


def get_all_events() -> list:
    """Retrieve all events sorted by date descending."""
    sql = """
        SELECT e.*, u.name as organizer_name,
               (SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.id) as registered_count,
               (SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.id AND r.status = 'attended') as attended_count
        FROM events e
        LEFT JOIN users u ON e.created_by = u.id
        ORDER BY e.date ASC, e.time ASC;
    """
    return fetch_all(sql)


def get_upcoming_events(category: str = None, search: str = None) -> list:
    """
    Retrieve upcoming & ongoing events sorted by date ascending.
    Optionally filter by category or text search.
    """
    query = """
        SELECT e.*, u.name as organizer_name,
               (SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.id) as registered_count,
               (SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.id AND r.status = 'attended') as attended_count
        FROM events e
        LEFT JOIN users u ON e.created_by = u.id
        WHERE e.status IN ('upcoming', 'ongoing')
    """
    params = []

    if category and category.lower() != "all":
        query += " AND LOWER(e.category) = ?"
        params.append(category.lower())

    if search and search.strip():
        query += " AND (LOWER(e.title) LIKE ? OR LOWER(e.venue) LIKE ? OR LOWER(e.club) LIKE ?)"
        wildcard = f"%{search.strip().lower()}%"
        params.extend([wildcard, wildcard, wildcard])

    query += " ORDER BY e.date ASC, e.time ASC;"
    return fetch_all(query, tuple(params))


def get_past_events(category: str = None, search: str = None) -> list:
    """
    Retrieve completed/past events sorted by date descending.
    """
    query = """
        SELECT e.*, u.name as organizer_name,
               (SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.id) as registered_count,
               (SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.id AND r.status = 'attended') as attended_count
        FROM events e
        LEFT JOIN users u ON e.created_by = u.id
        WHERE e.status = 'completed'
    """
    params = []

    if category and category.lower() != "all":
        query += " AND LOWER(e.category) = ?"
        params.append(category.lower())

    if search and search.strip():
        query += " AND (LOWER(e.title) LIKE ? OR LOWER(e.venue) LIKE ? OR LOWER(e.club) LIKE ?)"
        wildcard = f"%{search.strip().lower()}%"
        params.extend([wildcard, wildcard, wildcard])

    query += " ORDER BY e.date DESC, e.time DESC;"
    return fetch_all(query, tuple(params))


def get_event_stats(event_id: int) -> dict:
    """Get registration and attendance metrics for a specific event."""
    event = get_event_by_id(event_id)
    if not event:
        return {}

    capacity = event["capacity"]
    registered = event["registered_count"]
    attended = event["attended_count"]
    remaining = max(0, capacity - registered)
    turnout_pct = round((attended / registered * 100), 1) if registered > 0 else 0.0

    return {
        "event_id": event_id,
        "title": event["title"],
        "capacity": capacity,
        "registered": registered,
        "attended": attended,
        "remaining_seats": remaining,
        "turnout_pct": turnout_pct,
        "is_full": remaining == 0
    }
