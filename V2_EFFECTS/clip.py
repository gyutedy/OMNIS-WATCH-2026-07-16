"""
OMNIS-WATCH V2 — Clipping + Effets visuels
Script principal : coupe + redimensionne + texte + volume + speed + blur-pad + effets.
Utilise FFmpeg uniquement.
"""
import subprocess
import json
from pathlib import Path
from typing import Optional

from effects import build_effects_chain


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
    effects: Optional[dict] = None,
    fps: int = 30,
) -> str:
    """
    Coupe, redimensionne, ajoute du texte, volume, speed, blur-pad, effets visuels.
    """
    # ─── Calcul durée du clip ───
    def parse_ts(ts):
        ts = ts.strip()
        if ":" in ts:
            p = [float(x) for x in ts.split(":")]
            if len(p) == 3: return p[0]*3600 + p[1]*60 + p[2]
            if len(p) == 2: return p[0]*60 + p[1]
            return p[0]
        return float(ts)

    in_sec = parse_ts(str(in_timestamp))
    out_sec = parse_ts(str(out_timestamp)) if out_timestamp else in_sec + 60
    clip_duration = out_sec - in_sec
    if speed != 1.0:
        clip_duration = clip_duration / speed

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

    # ─── Construire chaîne d'effets ───
    effect_filters = build_effects_chain(effects, width, height, clip_duration, fps)

    # ─── Construire la commande ───
    cmd = ["ffmpeg", "-y", "-ss", str(in_timestamp)]
    if out_timestamp:
        cmd.extend(["-to", str(out_timestamp)])
    cmd.extend(["-i", input_path])

    use_complex = blur_pad and width == 1080 and height == 1920

    if use_complex:
        # ─── Blur-pad avec filter_complex ───
        fc_parts = []
        fc_parts.append("[0:v]split=2[orig][bg]")
        fc_parts.append(
            "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,boxblur=20:20[blurred]"
        )

        if speed != 1.0:
            fc_parts.append(
                f"[orig]scale=1080:1920:force_original_aspect_ratio=decrease,"
                f"setpts={1.0/speed:.4f}*PTS[scaled]"
            )
        else:
            fc_parts.append(
                "[orig]scale=1080:1920:force_original_aspect_ratio=decrease[scaled]"
            )

        fc_parts.append("[blurred][scaled]overlay=(W-w)/2:(H-h)/2[base]")

        # Appliquer les effets sur [base]
        current_label = "[base]"
        for i, eff in enumerate(effect_filters):
            next_label = f"[eff{i}]"
            fc_parts.append(f"{current_label}{eff}{next_label}")
            current_label = next_label

        # Drawtext sur le résultat final
        if text:
            escaped = escape_text(text)
            y_expr = "(h*0.15)-th" if text_position == "top" else "(h*0.85)-th"
            fc_parts.append(
                f"{current_label}drawtext=text='{escaped}':"
                f"fontcolor={text_color}:fontsize={text_fontsize}:"
                f"borderw=3:bordercolor={text_border_color}:"
                f"x=(w-text_w)/2:y={y_expr}[out]"
            )
            map_label = "[out]"
        else:
            # Renommer le dernier label en [out]
            if current_label != "[base]":
                fc_parts.append(f"{current_label}copy[out]")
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

        # Ajouter les effets
        vf_parts.extend(effect_filters)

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
