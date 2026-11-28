---
name: saree-shorts
description: Create branded, vertical product slideshow videos from a folder of original clothing photos, using the Saree Studio price and WhatsApp layout.
---

# Saree Studio Shorts

Use this skill for requests to create product Shorts in the approved Saree Studio style. Preserve source files; never regenerate, retouch or overwrite the photographs. The user chose full-frame video with gentle pans to reveal wider photos, which necessarily crops edges at any single moment. Keep overlays separate from the source images. Do not remove embedded marks unless requested; if requested, cover them with an overlay rather than editing the photos.

Use the user's approved red price tag: a left-pointing tag at the lower right, with a white rupee symbol and white price, pointing toward the product. The tag gently moves; keep it above the WhatsApp bar and away from faces. Change the numeric price for each folder, never substitute "Rs.". Use the approved position sample `output/short4-tag-position-4.jpg` in the Saree workspace as a visual reference when available.

1. Inspect the image folder and its details file. Confirm conflicting or missing prices rather than assuming. Images are sorted naturally by number.
2. Render using `scripts/render.py` with the folder, output path, and confirmed price. It uses the assets beside this skill, Pillow and imageio-ffmpeg. From the project root, an installed skill can be run with `.venv/bin/python "$HOME/.codex/skills/saree-shorts/scripts/render.py" short2 output/short2.mp4 --price 1500`. Two seconds per image is the default. Use `--static-indices 1,2` where moving a photo would expose a covered mark or move the model out of view. Use `--focus 26:0.75` for an off-center subject, and `--cover-bottom 32` only where a source photo contains a conflicting price the user has authorized replacing in the video.
3. Inspect frames from the opening, middle and end, including unusually wide images. Check the exact price, contact number, crops, pan and overlays. The first frame must show a photo immediately. Mention any important crop or overlay limitations to the user.

The script produces a silent 1080×1920 H.264 MP4; do not add music or publish unless requested. The logo and contact assets are derived from the user's approved design; the phone number is +91 9482139197.
