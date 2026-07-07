"""
OMNIS-WATCH V1 — Interface CLI
Usage : python cli.py --input video.mp4 --in 00:00:05 --out 00:00:15 --text "Poursuite"
"""
import argparse
import sys
from pathlib import Path

from clip import clip_video, get_video_info


def main():
    parser = argparse.ArgumentParser(
        description="OMNIS-WATCH V1 — Clipping vidéo (coupe + format 9:16 + texte)"
    )
    parser.add_argument("--input", "-i", required=True, help="Vidéo source")
    parser.add_argument("--output", "-o", default=None, help="Fichier de sortie (défaut: output/clip.mp4)")
    parser.add_argument("--in", dest="in_ts", default="00:00:00", help="Timestamp de début (HH:MM:SS)")
    parser.add_argument("--out", dest="out_ts", default=None, help="Timestamp de fin (HH:MM:SS)")
    parser.add_argument("--width", type=int, default=1080, help="Largeur (défaut 1080)")
    parser.add_argument("--height", type=int, default=1920, help="Hauteur (défaut 1920)")
    parser.add_argument("--text", "-t", default=None, help="Texte à afficher")
    parser.add_argument("--text-pos", default="bottom", choices=["top", "bottom"], help="Position du texte")
    parser.add_argument("--text-size", type=int, default=56, help="Taille du texte")
    parser.add_argument("--volume", type=int, default=100, help="Volume audio en % (100=original, 0=muet)")
    parser.add_argument("--info", action="store_true", help="Afficher les infos de la vidéo et quitter")

    args = parser.parse_args()

    # Mode info
    if args.info:
        info = get_video_info(args.input)
        streams = info.get("streams", [])
        for s in streams:
            if s.get("codec_type") == "video":
                print(f"Vidéo : {s['width']}x{s['height']} | {s.get('codec_name', '?')} | {s.get('r_frame_rate', '?')} fps")
            elif s.get("codec_type") == "audio":
                print(f"Audio : {s.get('codec_name', '?')} | {s.get('sample_rate', '?')} Hz")
        print(f"Durée : {info.get('format', {}).get('duration', '?')}s")
        return

    # Output par défaut
    if args.output:
        output_path = args.output
    else:
        Path("output").mkdir(exist_ok=True)
        output_path = "output/clip.mp4"

    # Lancer le clipping
    print(f"🎬 Clipping de {args.input}")
    print(f"   IN: {args.in_ts} | OUT: {args.out_ts or 'fin'}")
    print(f"   Format: {args.width}x{args.height}")
    if args.text:
        print(f"   Texte: \"{args.text}\" ({args.text_pos})")

    clip_video(
        input_path=args.input,
        output_path=output_path,
        in_timestamp=args.in_ts,
        out_timestamp=args.out_ts,
        width=args.width,
        height=args.height,
        text=args.text,
        text_position=args.text_pos,
        text_fontsize=args.text_size,
        volume=args.volume,
    )

    print(f"\n✅ Terminé ! Clip sauvegardé : {output_path}")


if __name__ == "__main__":
    main()
