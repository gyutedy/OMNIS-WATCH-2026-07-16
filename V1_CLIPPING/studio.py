"""
studio.py — OMNIS-WATCH V1 : interface Streamlit pour le clipping.

Adapté de ANGRON-V2/HOOK_STUDIO/studio.py.

Workflow :
  1. Upload une vidéo
  2. Preview + ajuster IN/OUT, format, blur-pad, speed, texte, volume
  3. CUT → clip généré → preview + download

Lancer :
  streamlit run V1_CLIPPING/studio.py
"""
import tempfile
import os
from pathlib import Path

import streamlit as st

from clip import clip_video, get_video_info

# ─── Config ───
st.set_page_config(page_title="OMNIS-WATCH V1", page_icon="⚔️", layout="wide")

# ─── Style Death Watch ───
st.markdown("""
<style>
    .stApp { background-color: #0a0a0a; }
    h1, h2, h3 { color: #e0e0e0 !important; letter-spacing: 2px; }
    h1 { border-bottom: 1px solid #333; padding-bottom: 10px; }
    .stMarkdown, p, span, label { color: #c0c0c0 !important; }
    .stButton > button[kind="primary"] {
        background-color: #8b0000 !important;
        color: #e0e0e0 !important;
        border: 1px solid #5a0000 !important;
        border-radius: 2px !important;
        font-weight: bold !important;
        letter-spacing: 3px !important;
        text-transform: uppercase !important;
    }
    .stButton > button[kind="primary"]:hover { background-color: #a00000 !important; }
    .stButton > button {
        background-color: #1a1a1a !important;
        color: #c0c0c0 !important;
        border: 1px solid #333 !important;
        border-radius: 2px !important;
    }
    .stSlider > div > div > div > div { background-color: #8b0000 !important; }
    .stFileUploader > div { border: 1px dashed #333 !important; background-color: #111 !important; border-radius: 2px !important; }
    .stFileUploader > div:hover { border-color: #8b0000 !important; }
    .stRadio > div { color: #c0c0c0 !important; }
    .stCheckbox > div { color: #c0c0c0 !important; }
    .stMetric { background-color: #111; border: 1px solid #333; padding: 10px; border-radius: 2px; }
    .stMetric label { color: #888 !important; font-size: 0.8em !important; text-transform: uppercase; letter-spacing: 1px; }
    .stCaption { color: #666 !important; font-family: 'Courier New', monospace !important; }
    footer { display: none !important; }
    #MainMenu { display: none !important; }
</style>
""", unsafe_allow_html=True)

# ─── Header ───
st.title("⚔️ OMNIS-WATCH V1")
st.caption("Clipping vidéo — coupe • format • blur-pad • speed • texte • volume")

# ─── Dossiers temp ───
TMP_DIR = Path(tempfile.gettempdir()) / "omnis_watch"
TMP_DIR.mkdir(exist_ok=True)

# ─── Section 1 : Upload ───
st.header("1. Source")
uploaded = st.file_uploader("Upload une vidéo", type=["mp4", "mkv", "avi", "mov", "webm"])

if uploaded is not None:
    # Sauvegarder
    input_path = TMP_DIR / f"input_{uploaded.name}"
    with open(input_path, "wb") as f:
        f.write(uploaded.read())

    # Infos vidéo
    try:
        info = get_video_info(str(input_path))
        streams = info.get("streams", [])
        v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
        a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
        duration = float(info.get("format", {}).get("duration", 0))
        vw = int(v_stream.get("width", 0))
        vh = int(v_stream.get("height", 0))
        has_audio = a_stream is not None
    except Exception as e:
        st.error(f"Erreur lecture vidéo : {e}")
        duration = 60.0
        vw = vh = 0
        has_audio = False

    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Résolution", f"{vw}×{vh}")
    col2.metric("Durée", f"{duration:.1f}s")
    col3.metric("Audio", "OUI" if has_audio else "NON")
    col4.metric("Taille", f"{uploaded.size / 1024 / 1024:.1f} MB")

    # ─── Section 2 : Preview + Trim ───
    st.header("2. Preview & Découpe")
    st.video(str(input_path))

    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("✂️ Coupe")
        in_sec = st.slider("IN (secondes)", 0.0, max(duration, 0.1), 0.0, 0.1)
        out_sec = st.slider("OUT (secondes)", 0.0, max(duration, 0.1), min(duration, 10.0), 0.1)
        clip_dur = max(0, out_sec - in_sec)
        st.info(f"Durée du clip : **{clip_dur:.1f}s**")

        st.subheader("⚡ Speed")
        speed = st.slider("Vitesse", 0.5, 2.0, 1.0, 0.05, help="1.0 = normal, 0.5 = moitié vitesse, 2.0 = double vitesse")
        st.caption(f"{speed:.2f}x")

    with col_right:
        st.subheader("⚙️ Paramètres")

        # Format
        fmt = st.radio("Format", ["9:16 (1080×1920)", "16:9 (1920×1080)", "1:1 (1080×1080)"], index=0)
        if "9:16" in fmt:
            width, height = 1080, 1920
        elif "16:9" in fmt:
            width, height = 1920, 1080
        else:
            width, height = 1080, 1080

        # Blur-pad (uniquement pour 9:16)
        blur_pad = False
        if width == 1080 and height == 1920:
            blur_pad = st.checkbox(
                "Blur-pad (background flouté)",
                value=False,
                help="Si activé : la vidéo est centrée sur un fond flouté. Si désactivé : la vidéo est étirée pour remplir l'écran."
            )

        # Texte
        st.subheader("📝 Texte")
        text = st.text_input("Texte à afficher", placeholder="Ex: The officer locks on...")
        text_pos = st.radio("Position du texte", ["Bas", "Haut"], horizontal=True)
        text_size = st.slider("Taille du texte", 32, 96, 56)

        # Volume
        st.subheader("🔊 Volume")
        volume = st.slider("Volume audio (%)", 0, 200, 100, 5, help="100% = volume original")

    # ─── Section 3 : CUT ───
    st.header("3. CUT")

    can_cut = clip_dur > 0
    if not can_cut:
        st.warning("IN doit être avant OUT.")

    if st.button("⚔ GÉNÉRER LE CLIP ⚔", type="primary", disabled=not can_cut, use_container_width=True):
        output_path = str(TMP_DIR / "clip.mp4")

        # Convertir secondes en timestamp
        def to_ts(seconds):
            h = int(seconds // 3600)
            m = int((seconds % 3600) // 60)
            s = int(seconds % 60)
            ms = int((seconds - int(seconds)) * 1000)
            return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"

        with st.spinner("FFmpeg en cours..."):
            try:
                clip_video(
                    input_path=str(input_path),
                    output_path=output_path,
                    in_timestamp=to_ts(in_sec),
                    out_timestamp=to_ts(out_sec),
                    width=width,
                    height=height,
                    text=text if text else None,
                    text_position="bottom" if text_pos == "Bas" else "top",
                    text_fontsize=text_size,
                    volume=volume,
                    speed=speed,
                    blur_pad=blur_pad,
                )

                # ─── Section 4 : Résultat ───
                st.header("4. Résultat")
                st.video(output_path)

                # Download
                with open(output_path, "rb") as f:
                    st.download_button(
                        "📥 Télécharger le clip",
                        f.read(),
                        file_name="omnis_clip.mp4",
                        mime="video/mp4",
                        use_container_width=True,
                    )

                # Infos
                file_size = os.path.getsize(output_path) / (1024 * 1024)
                col_r1, col_r2, col_r3 = st.columns(3)
                col_r1.metric("Format", f"{width}×{height}")
                col_r2.metric("Durée", f"{clip_dur:.1f}s")
                col_r3.metric("Taille", f"{file_size:.1f} MB")

                # Log
                effects = []
                if blur_pad:
                    effects.append("blur-pad")
                if speed != 1.0:
                    effects.append(f"speed={speed:.2f}x")
                if text:
                    effects.append(f"text=\"{text}\"")
                if volume != 100:
                    effects.append(f"volume={volume}%")
                effects_str = " | ".join(effects) if effects else "aucun"

                st.code(
                    f"> ffmpeg -ss {to_ts(in_sec)} -to {to_ts(out_sec)} -i {input_path.name}\n"
                    f"> -vf scale={width}:{height}"
                    f"{' + blur-pad' if blur_pad else ''}"
                    f"{' + setpts' if speed != 1.0 else ''}"
                    f"{',drawtext=...' if text else ''}\n"
                    f"> -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 128k\n"
                    f"> Effets : {effects_str}\n"
                    f"> ✅ Clip généré : {file_size:.1f} MB",
                    language="bash",
                )

            except Exception as e:
                st.error(f"Erreur : {e}")

    # ─── Nettoyage ───
    if st.button("🧹 Nettoyer"):
        for f in TMP_DIR.glob("input_*"):
            try:
                f.unlink()
            except:
                pass
        st.rerun()

else:
    st.info("👆 Upload une vidéo pour commencer.")
