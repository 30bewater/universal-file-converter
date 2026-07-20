# Video and audio conversion

Use FFprobe before FFmpeg. Inspect the container, streams, codecs, duration, frame rate, dimensions, sample rate, channel layout, subtitles, attachments, chapters, and metadata.

```text
ffprobe -v error -show_format -show_streams -of json INPUT
```

## Decision rules

- Remux with stream copy only when every selected stream is valid in the target container.
- Re-encode when changing codecs, filtering, resizing, burning subtitles, normalizing audio, or making frame-accurate cuts.
- Map streams explicitly for multi-stream files. Preserve subtitles, chapters, language tags, and attachments only when the target supports them.
- Use quality-based encoding for an unconstrained file size; use two-pass or calculated bitrate only for a real size limit.
- Query hardware encoders before using them. Rate-control options are encoder-specific; do not apply software `-crf` assumptions to NVENC, QSV, AMF, or VideoToolbox.
- Keep stream keys, passwords, signed URLs, and tokens out of command history and logs.

## Safe patterns

Inspect available capabilities:

```text
ffmpeg -hide_banner -encoders
ffmpeg -hide_banner -muxers
ffmpeg -hide_banner -filters
```

Web-compatible H.264/AAC output:

```text
ffmpeg -i INPUT -map 0:v:0 -map 0:a? -c:v libx264 -crf 22 -preset medium -pix_fmt yuv420p -c:a aac -movflags +faststart OUTPUT.mp4
```

Audio extraction with explicit conversion:

```text
ffmpeg -i INPUT -map 0:a:0 -vn -c:a libmp3lame -q:a 2 OUTPUT.mp3
```

Lossless audio conversion:

```text
ffmpeg -i INPUT -map 0:a:0 -vn -c:a flac OUTPUT.flac
```

Use `-c copy` only after checking compatibility:

```text
ffmpeg -i INPUT -map 0 -c copy OUTPUT.mkv
```

## Validation

Run FFprobe on the output and compare required properties. For high-value work, decode a short sample or the full output to a null sink, confirm duration and stream counts, and visually or audibly inspect representative points. Report any dropped streams or metadata.
