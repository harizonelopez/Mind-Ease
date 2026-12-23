from django.core.exceptions import ValidationError


def validate_file_size(file, max_size):
    if file.size > max_size:
        raise ValidationError(
            f"File size cannot exceed {max_size // (1024 * 1024)} MB."
        )


def validate_audio_file(file):
    validate_file_size(file, 20 * 1024 * 1024)

    extension = file.name.lower().rsplit(".", 1)[-1]
    if extension not in ["mp3", "wav", "ogg"]:
        raise ValidationError("Only MP3, WAV and OGG audio files are allowed.")

    header = file.read(12)
    file.seek(0)

    valid = (
        (extension == "mp3" and (
            header.startswith(b"ID3")
            or (
                len(header) >= 2 and header[0] == 0xFF and (header[1] & 0xE0) == 0xE0
            )
        ))
        or (extension == "wav" and header.startswith(b"RIFF")
            and header[8:12] == b"WAVE")
        or (extension == "ogg" and header.startswith(b"OggS"))
    )
    if not valid:
        raise ValidationError("The uploaded file is not a valid audio file.")


def validate_video_file(file):
    validate_file_size(file, 100 * 1024 * 1024)

    extension = file.name.lower().rsplit(".", 1)[-1]
    if extension not in ["mp4", "webm", "mov"]:
        raise ValidationError("Only MP4, WebM and MOV video files are allowed.")

    header = file.read(12)
    file.seek(0)

    valid = (
        (extension in ["mp4", "mov"] and header[4:8] == b"ftyp") or (extension == "webm" and header.startswith(b"\x1a\x45\xdf\xa3"))
    )

    if not valid:
        raise ValidationError("The uploaded file is not a valid video file.")


def validate_thumbnail_file(file):
    validate_file_size(file, 5 * 1024 * 1024)
