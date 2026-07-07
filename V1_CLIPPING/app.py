"""
OMNIS-WATCH V1 — Interface Streamlit
Upload une vidéo, choisis IN/OUT, ajoute du texte, génère un clip 9:16.
Lancer : streamlit run V1_CLIPPING/app.py
"""
import streamlit as st
import tempfile
import os
from pathlib import Path

from clip import clip_video, get_video_info

st.set_page_config(page_title="OMNIS-WATCH V1 — Clipping", page_icon="⚔️", layout="centered")

st.title("⚔️ OMNIS-WATCH V1 — Clipping")
st.markdown("Coupe • Redimensionne • Texte → Short vertical 9:16")

# Upload
uploaded = st.file_uploader("Vidéo source", type=["mp4", "mkv", "avi", "mov", "webm"])

if uploaded is not None:
    # Sauvegarder temporairement
    tmp_dir = Path("output")
    tmp_dir.mkdir(exist_ok=True)
    input_path = tmp_dir / f"input_{uploaded.name}"
    with open(input_path, "wb") as f:
        f.write(uploaded.read())

    # Infos vidéo
    try:
        info = get_video_info(str(input_path))
        streams = info.get("streams", [])
        video_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
        duration = float(info.get("format", {}).get("duration", 0))
        w = int(video_stream.get("width", 0))
        h = int(video_stream.get("height", 0))

        col1, col2, col3 = st.columns(3)
        col1.metric("Résolution", f"{w}×{h}")
        col2.metric("Durée", f"{duration:.1f}s")
        col3.metric("FPS", video_stream.get("r_frame_rate", "?"))
    except Exception as e:
        st.error(f"Impossible de lire la vidéo : {e}")
        duration = 60.0

    st.divider()

    # Paramètres
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("✂️ Coupe")
        in_seconds = st.slider("Début (secondes)", 0.0, max(duration, 1.0), 0.0, 0.1)
        out_seconds = st.slider("Fin (secondes)", 0.0, max(duration, 1.0), min(duration, 10.0), 0.1)

        # Convertir en HH:MM:SS
        def to_ts(seconds):
            m, s = divmod(int(seconds), 60)
            h, m = divmod(m, 60)
            return f"{h:02d}:{m:02d}:{s:02d}"

        in_ts = to_ts(in_seconds)
        out_ts = to_ts(out_seconds)
        st.caption(f"IN: `{in_ts}` | OUT: `{out_ts}` | Durée clip: {out_seconds - in_seconds:.1f}s")

    with col_right:
        st.subheader("📝 Texte")
        text = st.text_input("Texte à afficher", placeholder="Ex: The officer locks onto the suspect.")
        text_pos = st.radio("Position", ["bottom", "top"], horizontal=True)
        text_size = st.slider("Taille", 32, 96, 56)

    st.divider()

    # Format
    st.subheader("📐 Format")
    col_w, col_h = st.columns(2)
    width = col_w.number_input("Largeur", value=1080, step=2)
    height = col_h.number_input("Hauteur", value=1920, step=2)

    # Génération
    if st.button("🎬 Générer le clip", type="primary", use_container_width=True):
        output_path = str(tmp_dir / "clip.mp4")

        with st.spinner("Génération en cours..."):
            try:
                clip_video(
                    input_path=str(input_path),
                    output_path=output_path,
                    in_timestamp=in_ts,
                    out_timestamp=out_ts,
                    width=int(width),
                    height=int(height),
                    text=text if text else None,
                    text_position=text_pos,
                    text_fontsize=int(text_size),
                )
                st.success("✅ Clip généré !")

                # Afficher la vidéo
                with open(output_path, "rb") as f:
                    st.video(f.read())

                # Lien de téléchargement
                with open(output_path, "rb") as f:
                    st.download_button(
                        "📥 Télécharger le clip",
                        f.read(),
                        file_name="clip.mp4",
                        mime="video/mp4",
                    )
            except Exception as e:
                st.error(f"Erreur : {e}")

    # Nettoyage
    if st.button("🧹 Nettoyer les fichiers temporaires"):
        for f in tmp_dir.glob("input_*"):
            f.unlink()
        st.rerun()
else:
    st.info("👆 Upload une vidéo pour commencer.")
