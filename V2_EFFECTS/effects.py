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
    center_x: float = 0.5,
    center_y: float = 0.5,
    curve: str = "linear",
) -> str:
    """
    Zoom cinématique progressif : 1.0x → intensity sur toute la durée.
    center_x, center_y : point de focus (0.0-1.0, défaut centre = 0.5).
    curve : 'linear', 'ease_in' (lent→vif), 'ease_out' (vif→lent).
    """
    total_frames = max(1, int(duration_seconds * fps))
    max_zoom = intensity

    # Expression de progression (on = frame de sortie, commence à 0)
    progress = f"min(on/{total_frames},1)"
    if curve == "ease_in":
        curved = f"pow({progress},2)"
    elif curve == "ease_out":
        curved = f"(1-pow(1-{progress},2))"
    else:  # linear
        curved = progress

    z_expr = f"1+({max_zoom}-1)*{curved}"

    # Centrage : top-left du crop = center - cropSize/2, clampé aux bords
    x_expr = (
        f"max(0,min(iw-iw/zoom,"
        f"{center_x:.4f}*iw-iw/zoom/2))"
    )
    y_expr = (
        f"max(0,min(ih-ih/zoom,"
        f"{center_y:.4f}*ih-ih/zoom/2))"
    )

    return (
        f"zoompan=z='{z_expr}':"
        f"x='{x_expr}':y='{y_expr}':"
        f"d={total_frames}:s={width}x{height}:fps={fps}"
    )


def effect_shake(
    intensity: int = 8,
    fps: int = 30,
) -> str:
    """Tremblement cinétique : oscillation sin/cos sur X et Y."""
    pad_px = intensity * 2
    return (
        f"crop=iw-{pad_px * 2}:ih-{pad_px * 2}:"
        f"iw/2-{pad_px}:ih/2-{pad_px},"
        f"pad=iw+{pad_px * 2}:ih+{pad_px * 2}:"
        f"{pad_px}+{intensity}*sin(n/{fps}*1.5):"
        f"{pad_px}+{intensity}*cos(n/{fps}*1.8)"
    )


def effect_fade_in(
    duration: float = 0.5,
    fps: int = 30,
) -> str:
    """Fondu d'entrée : noir → vidéo sur 'duration' secondes."""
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
    """Vignette : assombrissement des bords. intensity 0.0-1.0."""
    pi = 0.5 - (intensity * 0.3)
    return f"vignette=PI={pi:.2f}"


def effect_preset_4k() -> str:
    """Preset 4K : contraste + saturation + luminosité."""
    return "eq=contrast=1.15:saturation=1.08:brightness=1.02"


def build_effects_chain(
    effects_config: dict,
    width: int,
    height: int,
    duration_seconds: float,
    fps: int = 30,
) -> list:
    """
    Construit la liste ordonnée des filtres vidéo FFmpeg depuis la config.
    Ordre : preset4k → zoom → shake → vignette → fade_in → fade_out
    """
    if not effects_config:
        return []

    filters = []

    if effects_config.get("preset_4k", False):
        filters.append(effect_preset_4k())

    if effects_config.get("zoom_climax", False):
        filters.append(effect_zoom_climax(
            width=width,
            height=height,
            duration_seconds=duration_seconds,
            fps=fps,
            intensity=effects_config.get("zoom_intensity", 1.25),
            center_x=effects_config.get("zoom_center_x", 0.5),
            center_y=effects_config.get("zoom_center_y", 0.5),
            curve=effects_config.get("zoom_curve", "linear"),
        ))

    if effects_config.get("shake", False):
        filters.append(effect_shake(
            intensity=effects_config.get("shake_intensity", 8),
            fps=fps,
        ))

    if effects_config.get("vignette", False):
        filters.append(effect_vignette(
            intensity=effects_config.get("vignette_intensity", 0.5),
        ))

    if effects_config.get("fade_in", False):
        filters.append(effect_fade_in(
            duration=effects_config.get("fade_in_duration", 0.5),
            fps=fps,
        ))

    if effects_config.get("fade_out", False):
        filters.append(effect_fade_out(
            video_duration=duration_seconds,
            duration=effects_config.get("fade_out_duration", 0.5),
            fps=fps,
        ))

    return filters
