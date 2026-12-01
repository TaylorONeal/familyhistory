"""Shared schema for the image catalog. Imported by the other scripts."""
import os, re, sys, contextlib

CATALOG_COLUMNS = [
    "image_id", "original_filename", "original_path", "current_path", "new_name",
    "type", "group_id", "group_seq", "date", "date_basis", "place", "people",
    "transcription", "summary", "military_relevance", "evidence_notes",
    "privacy_flag", "rights", "review_status", "story_anchor",
]
# Columns an agent may write in a first-read row (paths come from the ID map).
AGENT_COLUMNS = [c for c in CATALOG_COLUMNS if c not in ("original_filename", "original_path", "current_path")]
REQUIRED = ["type", "new_name", "summary", "military_relevance", "evidence_notes"]

TYPES = {
    "photo", "photo_page", "postcard", "ticket", "pass_or_id", "letter", "envelope",
    "telegram", "vmail", "program", "military_doc", "certificate", "map", "clipping",
    "patch_insignia", "medal", "currency_coupon", "menu_or_card", "booklet_page", "poem",
    "drawing_or_art", "album_page_mixed", "cover_or_blank", "object_photo", "other",
}
RELEVANCE = {"high", "medium", "low", "none"}
DATE_BASIS = {"", "printed", "handwritten", "postmark", "caption", "inferred-from-content", "inferred-from-neighbors"}
REVIEW_STATUS = {"", "first-read", "second-read-confirmed", "second-read-corrected", "still-uncertain"}

ID_RE = re.compile(r"^[A-Z][A-Z0-9]{1,7}-\d{4}$")
GROUP_RE = re.compile(r"^GRP-\d{4}$")
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+){1,11}$")
NOTE_TO_SELF = re.compile(
    r"\b(TODO|FIXME|wait:|note to self|second read|first read|as an ai|i think|let me|placeholder)\b",
    re.IGNORECASE,
)
EM_DASH = "\u2014"


def relevance_ok(value):
    head = str(value).split(":")[0].strip().lower()
    return head in RELEVANCE


@contextlib.contextmanager
def file_lock(lock_path):
    """Exclusive advisory lock. Works on macOS/Linux; best effort elsewhere."""
    fh = open(lock_path, "w")
    try:
        try:
            import fcntl
            fcntl.flock(fh, fcntl.LOCK_EX)
        except ImportError:  # Windows: no fcntl; proceed without a lock
            pass
        yield
    finally:
        fh.close()


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)

# Narrower check for transcriptions, where a letter writer may legitimately say "I think".
NOTE_TO_SELF_TRANSCRIPTION = re.compile(
    r"\b(TODO|FIXME|wait:|note to self|second read|first read|as an ai)\b", re.IGNORECASE)
