import os
from mutagen import File as MutagenFile
from mutagen.mp3 import MP3
from mutagen.flac import FLAC
from mutagen.oggvorbis import OggVorbis
from mutagen.mp4 import MP4
from mutagen.id3 import ID3

SUPPORTED_EXTENSIONS = {".mp3", ".flac", ".ogg", ".m4a", ".mp4", ".aac", ".wav", ".wma", ".aiff"}


def is_supported(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    return ext in SUPPORTED_EXTENSIONS


def extract_metadata(filepath):
    """Extract metadata from an audio file. Returns a dict with title, artist, album, genre, duration_ms, cover_art."""
    result = {
        "title": os.path.splitext(os.path.basename(filepath))[0],
        "artist": "Unknown Artist",
        "album": "Unknown Album",
        "genre": "",
        "duration_ms": 0,
        "cover_art": None,
    }

    try:
        audio = MutagenFile(filepath)
    except Exception:
        return result

    if audio is None:
        return result

    # Duration
    if audio.info and hasattr(audio.info, "length"):
        result["duration_ms"] = int(audio.info.length * 1000)

    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".mp3":
        _extract_id3(filepath, result)
    elif ext == ".flac":
        _extract_vorbis(audio, result)
        _extract_flac_cover(audio, result)
    elif ext == ".ogg":
        _extract_vorbis(audio, result)
    elif ext in (".m4a", ".mp4", ".aac"):
        _extract_mp4(audio, result)
    elif ext == ".aiff":
        _extract_id3(filepath, result)

    return result


def _extract_id3(filepath, result):
    try:
        tags = ID3(filepath)
    except Exception:
        return

    if tags.get("TIT2"):
        result["title"] = str(tags["TIT2"])
    if tags.get("TPE1"):
        result["artist"] = str(tags["TPE1"])
    if tags.get("TALB"):
        result["album"] = str(tags["TALB"])
    if tags.get("TCON"):
        result["genre"] = str(tags["TCON"])

    # Cover art from APIC frames
    for key in tags:
        if key.startswith("APIC"):
            result["cover_art"] = tags[key].data
            break


def _extract_vorbis(audio, result):
    if audio.tags is None:
        return
    result["title"] = audio.tags.get("title", [result["title"]])[0]
    result["artist"] = audio.tags.get("artist", [result["artist"]])[0]
    result["album"] = audio.tags.get("album", [result["album"]])[0]
    result["genre"] = audio.tags.get("genre", [result["genre"]])[0]


def _extract_flac_cover(audio, result):
    if isinstance(audio, FLAC) and audio.pictures:
        result["cover_art"] = audio.pictures[0].data


def _extract_mp4(audio, result):
    tags = audio.tags
    if tags is None:
        return
    result["title"] = tags.get("\xa9nam", [result["title"]])[0]
    result["artist"] = tags.get("\xa9ART", [result["artist"]])[0]
    result["album"] = tags.get("\xa9alb", [result["album"]])[0]
    result["genre"] = tags.get("\xa9gen", [result["genre"]])[0]

    # Cover art
    covr = tags.get("covr")
    if covr:
        result["cover_art"] = bytes(covr[0])
