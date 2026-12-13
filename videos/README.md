# Videos TikTok (generados 100% con IA + código)

Videos verticales 9:16 (1080x1920, 30 fps) producidos con el pipeline de Vibe Code:
imágenes generadas con IA (Black Forest API), voz neuronal en español
(edge-tts, `es-MX-JorgeNeural`) y música compuesta proceduralmente con numpy.
El render es programático con Python (PIL + numpy) y la codificación con ffmpeg.

## Videos

| Archivo | Duración | Contenido |
|---|---|---|
| `damas-deporte-tiktok.mp4` | 38 s | "¿Por qué las Damas no se consideran deporte?" — narración completa + música: hook + 3 razones + giro "deporte mental" + CTA |
| `team-robots-legends-tiktok.mp4` | 10 s | Intro épica con voz y música Team Robots Legends (FUSAMO) para XRP / Iron Acress |

## Scripts

Los scripts que generan los frames y codifican el MP4 están en `scripts/`:

- `damas_render.py` — motor multi-escena (5 escenas con crossfade, Ken Burns,
  partículas, texto con glow, barra de progreso).
- `team_robots_render.py` — intro de una escena con zoom cinematográfico.
- `audio_build.py` — síntesis de música (kick/hats/bajo/pads con numpy), mezcla
  de narración con ducking automático y master final.

## Reproducir / re-renderizar

```bash
pip install pillow numpy imageio imageio-ffmpeg matplotlib
python scripts/damas_render.py
```

Cada script lee sus imágenes de escena (JPG) desde el directorio de ejecución
y escribe el `.mp4` resultante.
