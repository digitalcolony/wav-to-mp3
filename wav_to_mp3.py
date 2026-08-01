#!/usr/bin/env python3
"""Batch-convert WAV files to high-quality MP3 using ffmpeg."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

COMMON_ID3_FIELDS = [
    "artist",
    "album",
    "album_artist",
    "genre",
    "date",
    "track",
    "disc",
    "comment",
    "composer",
    "publisher",
]

ID3_ALIASES = {
    "comments": "comment",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert WAV files from an input folder to high-quality MP3 files."
    )
    parser.add_argument(
        "--input-dir",
        default="wav",
        help="Input directory containing WAV files (default: wav)",
    )
    parser.add_argument(
        "--output-dir",
        default="mp3",
        help="Output directory for MP3 files (default: mp3)",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Search for WAV files recursively in the input directory.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing MP3 files.",
    )
    parser.add_argument(
        "--settings-file",
        default="id3_defaults.json",
        help="JSON file with default ID3 values to apply (title is always auto-set).",
    )
    return parser.parse_args()


def find_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def list_wav_files(input_dir: Path, recursive: bool) -> list[Path]:
    pattern = "**/*.wav" if recursive else "*.wav"
    files = sorted(input_dir.glob(pattern))
    return [file for file in files if file.is_file()]


def load_default_id3_metadata(settings_file: Path) -> dict[str, str]:
    if not settings_file.exists():
        return {}

    raw = json.loads(settings_file.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Settings file must contain a JSON object.")

    metadata: dict[str, str] = {}
    for field in COMMON_ID3_FIELDS:
        value = raw.get(field, "")
        if value is None:
            continue
        value_text = str(value).strip()
        if value_text:
            metadata[field] = value_text

    # Allow Windows-style display naming in config files.
    for alias, canonical in ID3_ALIASES.items():
        if canonical in metadata:
            continue

        value = raw.get(alias, "")
        if value is None:
            continue
        value_text = str(value).strip()
        if value_text:
            metadata[canonical] = value_text

    return metadata


def convert_file(
    ffmpeg_bin: str,
    src: Path,
    dst: Path,
    overwrite: bool,
    default_metadata: dict[str, str],
) -> tuple[bool, str]:
    dst.parent.mkdir(parents=True, exist_ok=True)

    if dst.exists() and not overwrite:
        return True, f"Skipped (exists): {dst}"

    # -q:a 0 requests highest VBR quality with libmp3lame.
    # Place explicit metadata after -map_metadata so configured values override source tags.
    command = [
        ffmpeg_bin,
        "-y" if overwrite else "-n",
        "-i",
        str(src),
        "-vn",
        "-codec:a",
        "libmp3lame",
        "-q:a",
        "0",
        "-map_metadata",
        "0",
        "-id3v2_version",
        "3",
        "-write_id3v1",
        "1",
    ]

    for key, value in default_metadata.items():
        command.extend(["-metadata", f"{key}={value}"])

    command.extend([
        "-metadata",
        f"title={dst.stem}",
        str(dst),
    ])

    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )

    if result.returncode == 0:
        return True, f"Converted: {src} -> {dst}"

    error_text = result.stderr.strip() or "Unknown ffmpeg error"
    return False, f"Failed: {src}\n{error_text}"


def main() -> int:
    args = parse_args()
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    settings_file = Path(args.settings_file)

    ffmpeg_bin = find_ffmpeg()
    if not ffmpeg_bin:
        print("Error: ffmpeg was not found in PATH.")
        print("Install ffmpeg and ensure it is available from your terminal.")
        return 2

    if not input_dir.exists() or not input_dir.is_dir():
        print(f"Error: input directory does not exist: {input_dir}")
        return 2

    try:
        default_metadata = load_default_id3_metadata(settings_file)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: could not load settings file '{settings_file}': {exc}")
        return 2

    wav_files = list_wav_files(input_dir, args.recursive)
    if not wav_files:
        print(f"No WAV files found in: {input_dir}")
        return 0

    success_count = 0
    failure_count = 0

    for wav_file in wav_files:
        relative = wav_file.relative_to(input_dir)
        mp3_file = (output_dir / relative).with_suffix(".mp3")

        ok, message = convert_file(
            ffmpeg_bin,
            wav_file,
            mp3_file,
            args.overwrite,
            default_metadata,
        )
        print(message)
        if ok:
            success_count += 1
        else:
            failure_count += 1

    print("\nDone.")
    print(f"Successful: {success_count}")
    print(f"Failed: {failure_count}")

    return 1 if failure_count else 0


if __name__ == "__main__":
    raise SystemExit(main())
