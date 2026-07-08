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
    """
    # ─── Filtres audio ───
    af_parts = []
    if speed != 1.0:
        af_parts.append(f"atempo={speed:.2f}")
    if volume != 100:
        af_parts.append(f"volume={volume / 100.0}")
    af_string = ",".join(af_parts) if af_parts else "anull"

    # ─── Échapper texte ───
    def escape_text(t):
        return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")

    # ─── Construire la commande ───
    cmd = ["ffmpeg", "-y", "-ss", in_timestamp]
    if out_timestamp:
        cmd.extend(["-to", out_timestamp])
    cmd.extend(["-i", input_path])

    use_complex = blur_pad and width == 1080 and height == 1920

    if use_complex:
        # ─── Blur-pad avec filter_complex ───
        # split → bg (flouté agrandi) + orig (centré)
        # Puis speed + drawtext sur le résultat
        fc_parts = []
        fc_parts.append("[0:v]split=2[orig][bg]")
        fc_parts.append(
            "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,boxblur=20:20[blurred]"
        )

        # Speed sur la vidéo originale avant overlay
        if speed != 1.0:
            fc_parts.append(
                f"[orig]scale=1080:1920:force_original_aspect_ratio=decrease,"
                f"setpts={1.0/speed:.4f}*PTS[scaled]"
            )
        else:
            fc_parts.append(
                "[orig]scale=1080:1920:force_original_aspect_ratio=decrease[scaled]"
            )

        # Overlay
        fc_parts.append("[blurred][scaled]overlay=(W-w)/2:(H-h)/2[base]")

        # Drawtext sur le résultat
        if text:
            escaped = escape_text(text)
            y_expr = "(h*0.15)-th" if text_position == "top" else "(h*0.85)-th"
            fc_parts.append(
                f"[base]drawtext=text='{escaped}':"
                f"fontcolor={text_color}:fontsize={text_fontsize}:"
                f"borderw=3:bordercolor={text_border_color}:"
                f"x=(w-text_w)/2:y={y_expr}[out]"
            )
            map_label = "[out]"
        else:
            map_label = "[base]"

        filter_complex = ";".join(fc_parts)
        cmd.extend(["-filter_complex", filter_complex])
        cmd.extend(["-map", map_label])
        cmd.extend(["-map", "0:a?"])

    else:
        # ─── Scale simple avec -vf ───
        vf_parts = [f"scale={width}:{height},setsar=1"]

        if speed != 1.0:
            vf_parts.append(f"setpts={1.0/speed:.4f}*PTS")

        if text:
            escaped = escape_text(text)
            y_expr = "(h*0.15)-th" if text_position == "top" else "(h*0.85)-th"
            vf_parts.append(
                f"drawtext=text='{escaped}':"
                f"fontcolor={text_color}:fontsize={text_fontsize}:"
                f"borderw=3:bordercolor={text_border_color}:"
                f"x=(w-text_w)/2:y={y_expr}"
            )

        vf_string = ",".join(vf_parts)
        cmd.extend(["-vf", vf_string])

    # ─── Audio + encodage ───
    cmd.extend(["-af", af_string])
    cmd.extend(["-c:v", "libx264", "-preset", "fast", "-crf", "18"])
    cmd.extend(["-c:a", "aac", "-b:a", "128k"])
    cmd.extend(["-movflags", "+faststart"])
    cmd.append(output_path)

    print(f"🎬 Commande FFmpeg : {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"❌ Erreur FFmpeg :\n{result.stderr[-2000:]}")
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
