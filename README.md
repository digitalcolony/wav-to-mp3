# WAV to MP3 Converter

Simple batch converter for turning WAV files into high-quality MP3 files.

## Folder Layout

- `wav/` -> Put input `.wav` files here
- `mp3/` -> Converted `.mp3` files are written here

## Requirements

1. Python 3.9+
2. ffmpeg installed and available in PATH

To verify ffmpeg is installed:

```bash
ffmpeg -version
```

## Usage

From the project root:

```bash
python wav_to_mp3.py
```

This will:

- Read WAV files from `wav/`
- Write MP3 files into `mp3/`
- Use high-quality LAME VBR settings (`-q:a 0`)
- Set MP3 ID3 title to the output filename (without `.mp3`)

## Optional Flags

- `--recursive` Search subfolders inside `wav/`
- `--overwrite` Overwrite existing MP3 files in `mp3/`
- `--input-dir <path>` Use a custom input folder
- `--output-dir <path>` Use a custom output folder

Examples:

```bash
python wav_to_mp3.py --recursive
python wav_to_mp3.py --overwrite
python wav_to_mp3.py --input-dir wav --output-dir mp3
```

## Notes

- If ffmpeg is not found, the script exits with a clear error message.
- Existing files are skipped unless `--overwrite` is provided.
