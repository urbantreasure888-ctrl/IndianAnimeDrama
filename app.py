import json
import re
from datetime import datetime, timezone

import streamlit as st

st.set_page_config(page_title="IndianAnimeDrama Studio", page_icon="🎬", layout="wide")

st.title("🎬 IndianAnimeDrama Studio")
st.caption("Script → character bible → scene beats → visual prompt drafts")

with st.sidebar:
    st.header("Project")
    project_name = st.text_input("Episode / project name", "My First Drama Episode")
    visual_style = st.selectbox("Visual style", [
        "2D Indian TV serial anime",
        "2D Indian storybook animation",
        "2D cinematic anime",
        "Flat 2D cartoon drama",
    ])
    aspect_ratio = st.selectbox("Frame", ["16:9", "9:16", "1:1"])
    language = st.selectbox("Script language", ["Hindi", "Hinglish", "English", "Mixed"])

st.subheader("1. Add your story")
script = st.text_area("Paste a scene or episode script", height=220,
    placeholder="Yahan apni kahani, narration aur character dialogues paste karein...")

st.subheader("2. Character bible")
st.caption("Har recurring character ko alag line mein likhein. Appearance details har scene mein reuse hongi.")
characters_text = st.text_area("Character details", height=150,
    placeholder="Radha: 22-year-old woman, long black braid, yellow saree, expressive eyes\nMohan: 25-year-old man, short wavy hair, cream kurta...")

st.subheader("3. Episode and scene planning")
episode_minutes = st.selectbox("Target total episode length", [1, 3, 5, 10, 15], index=3, format_func=lambda x: f"{x} minute(s)")
scene_size = st.selectbox("Approximate length of each scene", ["5–8 seconds", "8–12 seconds", "12–20 seconds"])
camera_notes = st.text_input("Overall direction",
    "Clear expressions, readable staging, gentle cinematic camera movement, consistent character design")

def split_script(text):
    chunks = [x.strip() for x in re.split(r"\n\s*\n|(?<=[.!?।])\s+", text) if x.strip()]
    return chunks

def parse_characters(text):
    result = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        name, sep, description = line.partition(":")
        if not sep:
            name, description = f"Character {len(result)+1}", line
        result.append({"name": name.strip(), "appearance": description.strip()})
    return result

if st.button("Create storyboard draft", type="primary", use_container_width=True):
    if not script.strip():
        st.warning("Pehle script paste karein.")
    else:
        beats = split_script(script)
        st.session_state["draft"] = {
            "project": project_name, "style": visual_style,
            "aspect_ratio": aspect_ratio, "language": language,
            "target_episode_minutes": episode_minutes,
            "scene_length": scene_size, "direction": camera_notes,
            "characters": parse_characters(characters_text),
            "scenes": [{"scene": i + 1, "script_beat": beat, "visual_prompt": ""}
                       for i, beat in enumerate(beats)],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

if "draft" in st.session_state:
    draft = st.session_state["draft"]
    st.divider()
    st.subheader("4. Review and edit scene beats")
    scene_seconds = {"5–8 seconds": 6.5, "8–12 seconds": 10, "12–20 seconds": 16}[draft["scene_length"]]
    estimated_scene_count = round(draft["target_episode_minutes"] * 60 / scene_seconds)
    st.info(
        f"Target episode: {draft['target_episode_minutes']} minute(s). "
        f"At about {scene_seconds:g} seconds per scene, plan for roughly "
        f"{estimated_scene_count} scenes. Your pasted script is split into {len(draft['scenes'])} draft beats; "
        "add more script/action beats if needed. This is a planning estimate, not automatic video generation."
    )
    st.caption("Yeh first-pass text segmentation hai, AI-generated final storyboard nahi. Har scene ko review aur edit karein.")
    for scene in draft["scenes"]:
        with st.expander(f"Scene {scene['scene']}", expanded=scene["scene"] == 1):
            scene["script_beat"] = st.text_area("Narration / dialogue / action",
                scene["script_beat"], key=f"beat_{scene['scene']}")
            character_lock = "; ".join(
                c["name"] + " — " + c["appearance"] for c in draft["characters"]
            )
            default_prompt = (
                f"{draft['style']}, {draft['aspect_ratio']} frame. "
                f"Scene action: {scene['script_beat']}. "
                f"Character continuity: {character_lock}. "
                f"Direction: {draft['direction']}. "
                "Keep face, hairstyle, costume and proportions consistent. "
                "No extra limbs, no costume changes, no text or watermark."
            )
            scene["visual_prompt"] = st.text_area("Visual prompt draft (edit before use)",
                scene.get("visual_prompt") or default_prompt, height=130,
                key=f"prompt_{scene['scene']}")

    st.subheader("5. Export")
    export_data = json.dumps(draft, ensure_ascii=False, indent=2)
    st.download_button("⬇️ Download storyboard JSON", data=export_data,
        file_name="indian_anime_drama_storyboard.json",
        mime="application/json", use_container_width=True)
    st.success(f"{len(draft['scenes'])} scene beat(s) ready for review.")

st.divider()
st.caption("Starter build • Video rendering, AI voice and model integrations are planned stages, not enabled in this version.")
