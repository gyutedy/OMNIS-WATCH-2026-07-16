"""
OMNIS-WATCH V1 — Clipping
Script principal : coupe + redimensionne + texte + volume + speed + blur-pad.
Utilise FFmpeg uniquement.
"""
import subprocess
import json
from pathlib import Path
from typing import Optional


def clip_video(
    input_path: str,
    output_path: str,
    in_timestamp: str = "00:00:00",
    out_timestamp: str = None,
    width: int = 1080,
    height: int = 1920,
    text: Optional[str] = None,
    text_position: str = "bottom",
    text_fontsize: int = 56,
    text_color: str = "white",
    text_border_color: str = "black",
    volume: int = 100,
    speed: float = 1.0,
    blur_pad: bool = False,
) -> str:
    """
    Coupe, redimensionne, ajoute du texte, volume, speed, blur-pad.

    Args:
        input_path: Chemin de la vidéo source
        output_path: Chemin de sortie du clip
        in_timestamp: Timestamp de début (HH:MM:SS.mmm ou secondes)
        out_timestamp: Timestamp de fin. Si None, va jusqu'à la fin.
        width: Largeur de sortie
        height: Hauteur de sortie
        text: Texte à afficher (optionnel)
        text_position: "bottom" ou "top"
        text_fontsize: Taille de la police
        text_color: Couleur du texte
        text_border_color: Couleur du contour
        volume: Volume en % (100 = original, 0 = muet, 200 = double)
        speed: Vitesse (1.0 = normal, 0.5 = moitié, 2.0 = double)
        blur_pad: Si True et format 9:16, utilise blur-pad au lieu de scale simple

    Returns:
        Chemin du fichier de sortie
    """
    # ─── Filtres vidéo ───
    vf_parts = []

    # Format + blur-pad
    if blur_pad and width == 1080 and height == 1920:
        # Blur-pad : background flouté + vidéo centrée
        vf_parts.append(
            "split[orig][bg];"
            "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,boxblur=20:20[blurred];"
            "[orig]scale=1080:1920:force_original_aspect_ratio=decrease[scaled];"
            "[blurred][scaled]overlay=(W-w)/2:(H-h)/2"
        )
    else:
        # Scale simple
        vf_parts.append(f"scale={width}:{height},setsar=1")

    # Speed (video)
    if speed != 1.0:
        vf_parts.append(f"setpts={1.0/speed:.4f}*PTS")

    # Texte
    if text:
        escaped_text = text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
        if text_position == "top":
            y_expr = f"(h*0.15)-th"
        else:
            y_expr = f"(h*0.85)-th"
        drawtext = (
            f"drawtext=text='{escaped_text}':"
            f"fontcolor={text_color}:"
            f"fontsize={text_fontsize}:"
            f"borderw=3:bordercolor={text_border_color}:"
            f"x=(w-text_w)/2:y={y_expr}"
        )
        vf_parts.append(drawtext)

    vf_string = ",".join(vf_parts)

    # ─── Filtres audio ───
    af_parts = []
    if speed != 1.0:
        af_parts.append(f"atempo={speed:.2f}")
    if volume != 100:
        af_parts.append(f"volume={volume / 100.0}")
    af_string = ",".join(af_parts) if af_parts else "anull"

    # ─── Commande FFmpeg ───
    cmd = ["ffmpeg", "-y", "-ss", in_timestamp]
    if out_timestamp:
        cmd.extend(["-to", out_timestamp])
    cmd.extend(["-i", input_path])
    cmd.extend(["-vf", vf_string])
    cmd.extend(["-af", af_string])
    cmd.extend(["-c:v", "libx264", "-preset", "fast", "-crf", "18"])
    cmd.extend(["-c:a", "aac", "-b:a", "128k"])
    cmd.extend(["-movflags", "+faststart"])
    cmd.append(output_path)

    print(f"🎬 Commande FFmpeg : {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"❌ Erreur FFmpeg :\n{result.stderr}")
        raise RuntimeError(f"FFmpeg a échoué : {result.returncode}")

    print(f"✅ Clip généré : {output_path}")
    return output_path


def get_video_info(video_path: str) -> dict:
    """Récupère les infos d'une vidéo via ffprobe."""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format", "-show_streams",
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"ffprobe a échoué : {result.stderr}")

    return json.loads(result.stdout)
