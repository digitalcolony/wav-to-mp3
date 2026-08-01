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
- Apply default ID3 values from `id3_defaults.json` when fields are non-blank

## ID3 Defaults Settings

The file `id3_defaults.json` lets you set default ID3 values for common fields.

- Blank values are ignored and not written.
- `title` is intentionally not part of this file because title is always set from the output filename.
- Use either `comment` or `comments`; both map to the MP3 comment field.
- MP3s are written with ID3v2.3 (and ID3v1 enabled) for better Windows Explorer tag compatibility.

Example:

```json
{
	"artist": "",
	"album": "",
	"album_artist": "",
	"genre": "",
	"date": "",
	"track": "",
	"disc": "",
	"comment": "",
	"composer": "",
	"publisher": ""
}
```

## Optional Flags

- `--recursive` Search subfolders inside `wav/`
- `--overwrite` Overwrite existing MP3 files in `mp3/`
- `--input-dir <path>` Use a custom input folder
- `--output-dir <path>` Use a custom output folder
- `--settings-file <path>` Use a custom ID3 defaults JSON file

Examples:

```bash
python wav_to_mp3.py --recursive
python wav_to_mp3.py --overwrite
python wav_to_mp3.py --input-dir wav --output-dir mp3
```

## Notes

- If ffmpeg is not found, the script exits with a clear error message.
- Existing files are skipped unless `--overwrite` is provided.
