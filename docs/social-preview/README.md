# Social Preview Kit

Reproducible generator for `docs/social-preview.jpg` (1280×640 JPEG, under GitHub's 1 MB limit, centered square-safe lockup).

## Rebuild

```bash
python3 docs/social-preview/render.py \
  --background docs/social-preview/background.jpg \
  --icon docs/social-preview/icon.svg \
  --name "IM Knowledge|Connector" \
  --size 60 \
  --veil 0.24 \
  --out docs/social-preview.jpg
```

## Square-crop check

```bash
ffmpeg -y -i docs/social-preview.jpg -vf "crop=640:640:320:0" /tmp/social-preview-square.jpg
```

## Background prompt

> Abstract expressive oil painting filling the whole frame, wide 16:9 aspect ratio: thick visible impasto brushstrokes, rich woven canvas texture, soft painterly blending, sweeping diagonal strokes, editorial OpenAI-blog-cover aesthetic. ABSOLUTELY NO text, letters, numbers, logos, symbols, icons, faces, hands, objects, or UI frames. Calm mid-tone center band so white typography stays legible. Dominant deep ocean teal, slate indigo, and calm cobalt blue with warm coral, amber gold, soft turquoise, and dusty rose accents along the outer edges.
