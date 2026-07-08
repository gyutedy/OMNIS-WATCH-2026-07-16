"""
OMNIS-WATCH V2 — Effets visuels
Chaque effet retourne un filtre FFmpeg à ajouter à la chaîne.
"""
from typing import Optional


def effect_zoom_climax(
    width: int,
    height: int,
    duration_seconds: float,
    fps: int = 30,
    intensity: float = 1.25,
) -> str:
    """
    Zoom cinématique progressif : 1.0x → intensity sur toute la durée.
    Utilise zoompan pour un zoom fluide frame par frame.
    """
    total_frames = int(duration_seconds * fps)
    max_zoom = intensity

    # zoompan : zoom progressif de 1.0 à max_zoom
    # On calcule le zoom par frame : z = 1 + (max_zoom - 1) * (frame / total)
    return (
        f"zoompan=z='1+({max_zoom}-1)*on/{total_frames}':"
        f"d={total_frames}:s={width}x{height}:fps={fps}"
    )


def effect_shake(
    intensity: int = 8,
    fps: int = 30,
) -> str:
    """
    Tremblement cinétique : oscillation sin/cos sur X et Y.
    Utilise crop + pad pour simuler le shake sans perdre de pixels.
    """
    # On crop légèrement plus petit puis on pad avec oscillation
    pad_px = intensity * 2
    return (
        f"crop=iw-{pad_px*2}:ih-{pad_px*2}:"
        f"iw/2-{pad_px}:ih/2-{pad_px},"
        f"pad=iw+{pad_px*2}:ih+{pad_px*2}:"
        f"{pad_px}+{intensity}*sin(n/{fps}*1.5):"
        f"{pad_px}+{intensity}*cos(n/{fps}*1.8)"
    )


def effect_fade_in(
    duration: float = 0.5,
    fps: int = 30,
) -> str:
    """Fondu d'entrée : noir → vidéo sur 'duration' secondes."""
    frames = int(duration * fps)
    return f"fade=t=in:st=0:d={duration}"


def effect_fade_out(
    video_duration: float,
    duration: float = 0.5,
    fps: int = 30,
) -> str:
    """Fondu de sortie : vidéo → noir sur 'duration' secondes à la fin."""
    start = max(0, video_duration - duration)
    return f"fade=t=out:st={start:.3f}:d={duration}"


def effect_vignette(
    intensity: float = 0.5,
) -> str:
    """
    Vignette : assombrissement progressif des bords.
    intensity : 0.0 = aucun, 1.0 = maximum.
    """
    # PI (point d'inflexion) : plus bas = vignette plus serrée
    pi = 0.5 - (intensity * 0.3)
    return f"vignette=PI={pi:.2f}"


def effect_preset_4k() -> str:
    """
    Preset 4K : contraste + saturation + luminosité légèrement augmentés.
    Simule un filtre de netteté "chirurgicale".
    """
    return "eq=contrast=1.15:saturation=1.08:brightness=1.02"


def build_effects_chain(
    effects_config: dict,
    width: int,
    height: int,
    duration_seconds: float,
    fps: int = 30,
) -> list:
    """
    Construit la liste des filtres vidéo d'effets à partir de la config.
    Retourne une liste de chaînes de filtres FFmpeg.
    """
    if not effects_config:
        return []

    filters = []

    # 1. Preset 4K (appliqué en premier)
    if effects_config.get("preset_4k", False):
        filters.append(effect_preset_4k())

    # 2. Zoom cinématique
    if effects_config.get("zoom_climax", False):
        intensity = effects_config.get("zoom_intensity", 1.25)
        filters.append(effect_zoom_climax(width, height, duration_seconds, fps, intensity))

    # 3. Shake
    if effects_config.get("shake", False):
        intensity = effects_config.get("shake_intensity", 8)
        filters.append(effect_shake(intensity, fps))

    # 4. Vignette
    if effects_config.get("vignette", False):
        intensity = effects_config.get("vignette_intensity", 0.5)
        filters.append(effect_vignette(intensity))

    # 5. Fade in (au début)
    if effects_config.get("fade_in", False):
        duration = effects_config.get("fade_in_duration", 0.5)
        filters.append(effect_fade_in(duration, fps))

    # 6. Fade out (à la fin)
    if effects_config.get("fade_out", False):
        duration = effects_config.get("fade_out_duration", 0.5)
        filters.append(effect_fade_out(duration_seconds, duration, fps))

    return filters
