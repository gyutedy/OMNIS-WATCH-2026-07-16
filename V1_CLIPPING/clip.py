"""
OMNIS-WATCH V1 — Clipping
Script principal : coupe + redimensionne + ajoute du texte sur une vidéo.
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
) -> str:
    """
    Coupe, redimensionne et ajoute du texte sur une vidéo.

    Args:
        input_path: Chemin de la vidéo source
        output_path: Chemin de sortie du clip
        in_timestamp: Timestamp de début (format HH:MM:SS ou secondes)
        out_timestamp: Timestamp de fin (format HH:MM:SS ou secondes). Si None, va jusqu'à la fin.
        width: Largeur de sortie (défaut 1080 pour 9:16)
        height: Hauteur de sortie (défaut 1920 pour 9:16)
        text: Texte à afficher sur la vidéo (optionnel)
        text_position: Position du texte ("bottom" ou "top")
        text_fontsize: Taille de la police
        text_color: Couleur du texte
        text_border_color: Couleur du contour du texte
        volume: Volume audio en pourcentage (100 = original, 0 = muet, 200 = double)

    Returns:
        Chemin du fichier de sortie
    """
    # Construire les filtres vidéo
    vf_filters = [f"scale={width}:{height},setsar=1"]

    # Ajouter le texte si fourni
    if text:
        # Échapper les caractères spéciaux pour FFmpeg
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
        vf_filters.append(drawtext)

    vf_string = ",".join(vf_filters)

    # Construire la commande FFmpeg
    cmd = ["ffmpeg", "-y"]

    # Positionner -ss avant -i pour un seek rapide (keyframe-based)
    cmd.extend(["-ss", in_timestamp])

    if out_timestamp:
        # Calculer la durée si on a un out_timestamp
        cmd.extend(["-to", out_timestamp])

    cmd.extend(["-i", input_path])
    cmd.extend(["-vf", vf_string])

    # Volume audio
    if volume != 100:
        volume_filter = f"volume={volume / 100.0}"
        cmd.extend(["-af", volume_filter])

    cmd.extend(["-c:a", "aac", "-b:a", "128k"])
    cmd.extend(["-c:v", "libx264", "-preset", "fast", "-crf", "18"])
    cmd.extend(["-movflags", "+faststart"])
    cmd.append(output_path)

    # Exécuter
    print(f"🎬 Commande FFmpeg : {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"❌ Erreur FFmpeg :\n{result.stderr}")
        raise RuntimeError(f"FFmpeg a échoué : {result.returncode}")

    print(f"✅ Clip généré : {output_path}")
    return output_path


def get_video_info(video_path: str) -> dict:
    """
    Récupère les infos d'une vidéo via ffprobe.
    """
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
