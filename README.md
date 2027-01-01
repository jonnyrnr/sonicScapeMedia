# Sonicscape Studio v1
Local procedural animatic for Freedom Is a Glitch. Original screenplay: jonnyrnr, CC BY 4.0 (see original PDF). This is a motion-blocking prototype, not photorealistic footage. Scratch speech is synthetic eSpeak, not final casting. No music, effects, or character likeness assets included.

## Kali / Debian
Install: `sudo apt update && sudo apt install -y python3 python3-pil ffmpeg espeak`

Run: `cd sonicscape && python3 studio.py --test && python3 studio.py --serve`

Open http://127.0.0.1:8877 on the same machine. Render preview (30s) or master animatic (90s). Both 640x360, 10 fps. Files appear in renders/. CLI: `python3 studio.py --render preview` or `python3 studio.py --render master`.

## Phone access via SSH
From Termux with SSH access to Kali: `ssh -N -L 8877:127.0.0.1:8877 USER@KALI_HOST` (replace with your actual SSH login and host). Keep the studio running on Kali, then open http://127.0.0.1:8877 in the phone browser. Server binds loopback only; do not expose it to the public internet.

## Verification
`python3 studio.py --test` checks scene frame generation and FFmpeg presence. After rendering: `ffprobe -v error -show_entries stream=codec_name,codec_type -of compact renders/preview.mp4`. Expect H.264 video and, if eSpeak is installed, AAC audio. Browser playback requires a user gesture on some devices. Scratch speech is aligned to scene starts; if speech exceeds scene duration the render fails rather than truncating it. Install espeak-ng or espeak for audio.

## Editing
scenes.json contains titles, colors and dialogue. studio.py contains procedural art and render logic. index.html is the dashboard. Render jobs run in the server process and are not resumed after shutdown. Render outputs are replaced atomically after success. The preview is 6 seconds per scene, master 18 seconds per scene. Longer dialogue may require changing timing. No external API, cloud service or paid model is required.
