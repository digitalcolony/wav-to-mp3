#!/usr/bin/env python3
"""Batch-convert WAV files to high-quality MP3 using ffmpeg."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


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
    return parser.parse_args()


def find_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def list_wav_files(input_dir: Path, recursive: bool) -> list[Path]:
    pattern = "**/*.wav" if recursive else "*.wav"
    files = sorted(input_dir.glob(pattern))
    return [file for file in files if file.is_file()]


def convert_file(ffmpeg_bin: str, src: Path, dst: Path, overwrite: bool) -> tuple[bool, str]:
    dst.parent.mkdir(parents=True, exist_ok=True)

    if dst.exists() and not overwrite:
        return True, f"Skipped (exists): {dst}"

    # -q:a 0 requests highest VBR quality with libmp3lame.
    # Place this after -map_metadata so title always matches output filename.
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
        "-metadata",
        f"title={dst.stem}",
        str(dst),
    ]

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

    ffmpeg_bin = find_ffmpeg()
    if not ffmpeg_bin:
        print("Error: ffmpeg was not found in PATH.")
        print("Install ffmpeg and ensure it is available from your terminal.")
        return 2

    if not input_dir.exists() or not input_dir.is_dir():
        print(f"Error: input directory does not exist: {input_dir}")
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

        ok, message = convert_file(ffmpeg_bin, wav_file, mp3_file, args.overwrite)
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
