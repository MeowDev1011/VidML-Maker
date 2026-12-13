# Videos TikTok (generados 100% con IA + código)

Videos verticales 9:16 (1080x1920, 30 fps) producidos con el pipeline de Vibe Code:
imágenes generadas con IA (Black Forest API) + renderizado programático con
Python (PIL + numpy) y codificación con ffmpeg.

## Videos

| Archivo | Duración | Contenido |
|---|---|---|
| `damas-deporte-tiktok.mp4` | 25 s | "¿Por qué las Damas no se consideran deporte?" — hook + 3 razones + giro "deporte mental" + CTA |
| `team-robots-legends-tiktok.mp4` | 10 s | Intro épica Team Robots Legends (FUSAMO) para XRP / Iron Acress |

## Scripts

Los scripts que generan los frames y codifican el MP4 están en `scripts/`:

- `damas_render.py` — motor multi-escena (5 escenas con crossfade, Ken Burns,
  partículas, texto con glow, barra de progreso).
- `team_robots_render.py` — intro de una escena con zoom cinematográfico.

## Reproducir / re-renderizar

```bash
pip install pillow numpy imageio imageio-ffmpeg matplotlib
python scripts/damas_render.py
```

Cada script lee sus imágenes de escena (JPG) desde el directorio de ejecución
y escribe el `.mp4` resultante.
