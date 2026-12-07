import json
import re
from datetime import datetime, timezone
import streamlit as st

st.set_page_config(page_title="IndianAnimeDrama Studio", page_icon="🎬", layout="wide")
st.title("🎬 IndianAnimeDrama Studio")
st.caption("Script → character bible → cinematic scene plan → image & video prompts")

DEFAULT_DIRECTION = """Create a premium 2D Indian TV serial anime drama with cinematic storytelling and realistic Indian emotional expressions.
CHARACTER CONSISTENCY: Keep each character's face, hairstyle, costume, body proportions and colour palette identical in every scene. Use only characters physically present or clearly visible in the current scene.
VISUAL STORYTELLING: Show the exact action described by the script. Use expressive faces, natural body language, believable Indian gestures and detailed Indian locations. Every scene must have a clear action and emotional purpose.
CAMERA: Use establishing wide shots, medium shots for conversations, close-ups for emotions and insert shots for important objects. Use one clear camera movement per shot: slow push-in, gentle pan, tilt or tracking.
LIGHTING: Use coherent lighting, detailed Indian interiors and consistent room layouts. Match lighting to the time and mood.
DIALOGUE: During character dialogue, show the speaker with natural lip movement and the correct emotion. Narration should use relevant cinematic visuals, not a character standing still.
CONTINUITY: Preserve screen direction, character positions, props, costumes, time of day and background details from the previous scene unless the script changes location.
ANIMATION: Include subtle purposeful movement: blinking, breathing, hand gestures, walking, cloth movement or object interaction. Avoid frozen slideshow-like scenes.
RESTRICTIONS: No face morphing, extra fingers, extra limbs, distorted expressions, random costume changes, floating objects, unnecessary transitions, captions, text or watermarks. Premium polished 2D Indian television serial anime, clean outlines, rich colours and cinematic composition."""

with st.sidebar:
    st.header("Project")
    project_name = st.text_input("Episode / project name", "My First Drama Episode")
    visual_style = st.selectbox("Visual style", ["2D Indian TV serial anime", "2D Indian storybook animation", "2D cinematic anime", "Flat 2D cartoon drama"])
    aspect_ratio = st.selectbox("Frame", ["16:9", "9:16", "1:1"])
    language = st.selectbox("Script language", ["Hindi", "Hinglish", "English", "Mixed"])

st.subheader("1. Add your story")
script = st.text_area("Paste the complete script (one dialogue or narration line per line is best)", height=240,
    placeholder="Narrator: Raat ke 11 baj rahe the.\nMeera: Itni raat ko ye chitthi kisne bheji?\nNarrator: Darwaze ke neeche se ek chitthi andar aayi...")
st.subheader("2. Character bible")
st.caption("Har recurring character ko alag line mein likhein: Name: appearance. Sirf relevant characters scene mein dikhaye jayenge.")
characters_text = st.text_area("Character details", height=150,
    placeholder="Meera: 20-year-old Indian girl, long black wavy hair, lavender salwar suit\nMaa: 45-year-old Indian woman, hair in bun, muted maroon saree")
st.subheader("3. Episode and scene planning")
col1, col2 = st.columns(2)
with col1:
    episode_minutes = st.selectbox("Target total episode length", [1, 3, 5, 10, 15], index=0, format_func=lambda x: f"{x} minute(s)")
with col2:
    scene_size = st.selectbox("Approximate length of each scene", ["5–8 seconds", "8–12 seconds", "12–20 seconds"], index=1)
camera_notes = st.text_area("Overall direction (master direction)", DEFAULT_DIRECTION, height=230)

def split_script_units(text):
    units = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        # Treat a script title as title-card metadata, not as a spoken story scene.
        if re.match(r"^(title|heading)\\s*:", line, flags=re.IGNORECASE):
            continue
        for part in re.split(r"(?<=[.!?।])\s+", line):
            if part.strip():
                units.append(part.strip())
    return units

def parse_characters(text):
    result = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        name, sep, description = line.partition(":")
        if sep and name.strip() and description.strip():
            result.append({"name": name.strip(), "appearance": description.strip()})
    return result

def word_count(text):
    return len(re.findall(r"\S+", text))

def pack_units(units, target_count):
    if not units:
        return []
    target_count = max(1, min(target_count, len(units)))
    target_words = max(1, sum(word_count(x) for x in units) / target_count)
    groups, current, count = [], [], 0
    for i, unit in enumerate(units):
        remaining_units = len(units) - i
        remaining_groups = target_count - len(groups)
        if current and count >= target_words and remaining_units >= remaining_groups:
            groups.append(current)
            current, count = [], 0
        current.append(unit)
        count += word_count(unit)
    if current:
        groups.append(current)
    while len(groups) < target_count:
        idx = max(range(len(groups)), key=lambda j: len(groups[j]))
        if len(groups[idx]) < 2:
            break
        mid = len(groups[idx]) // 2
        groups[idx:idx+1] = [groups[idx][:mid], groups[idx][mid:]]
    return groups

def classify_beat(beat):
    m = re.match(r"^([^:]{1,35}):\s*(.*)$", beat)
    if m:
        speaker, words = m.group(1).strip(), m.group(2).strip()
        if speaker.lower() in {"narrator", "voiceover", "voice over"}:
            return "narration", "Narrator"
        return "dialogue", speaker
    return "action_or_narration", ""

def present_characters(beat, characters, speaker):
    lower = beat.lower()
    found = []
    for c in characters:
        name = c["name"]
        if re.search(r"(?<!\w)" + re.escape(name.lower()) + r"(?!\w)", lower):
            found.append(c)
    if speaker:
        for c in characters:
            if c["name"].lower() == speaker.lower() and c not in found:
                found.append(c)
    # Avoid placing every character into every scene. User can add others via the editor.
    return found

def shot_suggestion(beat, kind):
    t = beat.lower()
    if any(x in t for x in ["chitthi", "letter", "tasveer", "photo", "darwaze", "phone", "haath"]):
        return "Insert / detail shot", "Focus on the important object or hand action; keep the character reaction in the composition."
    if kind == "dialogue":
        return "Medium close-up", "Frame the speaking character clearly; use a gentle push-in during the emotional line."
    if any(x in t for x in ["bhaagi", "pahunchi", "chali", "walk", "running", "andar aayi"]):
        return "Tracking medium shot", "Follow the character's movement smoothly and preserve screen direction."
    if any(x in t for x in ["aansu", "dar", "hairan", "shock", "kaamp", "ro"]):
        return "Emotional close-up", "Slow push-in on the face; show emotion through eyes and subtle body language."
    return "Cinematic medium / wide shot", "Establish the location and show one readable action with a gentle camera move."

if st.button("Create cinematic storyboard", type="primary", use_container_width=True):
    if not script.strip():
        st.warning("Pehle script paste karein.")
    else:
        units = split_script_units(script)
        seconds = {"5–8 seconds": 6.5, "8–12 seconds": 10, "12–20 seconds": 16}[scene_size]
        total_seconds = episode_minutes * 60
        target_count = max(1, round(total_seconds / seconds))
        groups = pack_units(units, target_count)
        characters = parse_characters(characters_text)
        scenes = []
        for i, group in enumerate(groups):
            beat = " ".join(group)
            kind, speaker = classify_beat(beat)
            visible = present_characters(beat, characters, speaker)
            shot, camera = shot_suggestion(beat, kind)
            scenes.append({
                "scene": i + 1,
                "estimated_duration_seconds": round(total_seconds / len(groups), 1),
                "beat_type": kind,
                "speaker": speaker,
                "script_beat": beat,
                "visible_characters": [c["name"] for c in visible],
                "character_appearances": [f'{c["name"]}: {c["appearance"]}' for c in visible],
                "location": "Infer from script; keep the same set until the script changes location.",
                "shot_type": shot,
                "camera_direction": camera,
                "character_action": "Animate the exact action in the script with natural blinking, breathing and purposeful gestures.",
                "facial_expression": "Match the emotion of the spoken line or narration; avoid a neutral expression by default.",
                "lighting_and_mood": "Match the time of day and emotional mood; maintain lighting continuity.",
                "continuity_from_previous_scene": "Continue previous location, screen direction, character positions and props unless the script indicates a change.",
                "image_prompt": "",
                "video_animation_prompt": ""
            })
        st.session_state["draft"] = {
            "project": project_name, "style": visual_style, "aspect_ratio": aspect_ratio, "language": language,
            "target_episode_minutes": episode_minutes, "scene_length": scene_size,
            "target_duration_seconds": total_seconds, "overall_direction": camera_notes,
            "characters": characters,
            "title_card": {"enabled": True, "text": project_name, "separate_from_story_scenes": True},
            "scenes": scenes, "created_at": datetime.now(timezone.utc).isoformat(),
            "generation_note": "Editable storyboard and prompt draft only; final images, audio and video are not generated."
        }

if "draft" in st.session_state:
    draft = st.session_state["draft"]
    st.divider()
    st.subheader("4. Review and edit your scenes")
    n = len(draft["scenes"])
    st.info(f"Target: {draft['target_episode_minutes']} minute(s) ({draft['target_duration_seconds']} sec). Scenes: {n}. Approximate duration per scene: {draft['target_duration_seconds'] / max(1,n):.1f} sec. Final runtime depends on dialogue delivery and editing.")
    st.caption("Title card story scene count mein include nahi hai. Har scene ko review karein.")
    for scene in draft["scenes"]:
        with st.expander(f"Scene {scene['scene']} • {scene['estimated_duration_seconds']} sec • {scene['beat_type']}", expanded=scene["scene"] == 1):
            k = scene["scene"]
            scene["script_beat"] = st.text_area("Script beat / dialogue", scene["script_beat"], key=f"beat_{k}")
            types = ["narration", "dialogue", "action_or_narration"]
            scene["beat_type"] = st.selectbox("Scene type", types, index=types.index(scene["beat_type"]), key=f"type_{k}")
            scene["speaker"] = st.text_input("Speaker (if dialogue)", scene["speaker"], key=f"speaker_{k}")
            scene["location"] = st.text_input("Location / background", scene["location"], key=f"location_{k}")
            names = [c["name"] for c in draft["characters"]]
            scene["visible_characters"] = st.multiselect("Characters visible in this scene", names,
                default=[x for x in scene["visible_characters"] if x in names], key=f"chars_{k}")
            scene["shot_type"] = st.text_input("Shot type", scene["shot_type"], key=f"shot_{k}")
            scene["camera_direction"] = st.text_area("Camera direction", scene["camera_direction"], key=f"camera_{k}")
            scene["character_action"] = st.text_area("Character action / movement", scene["character_action"], key=f"action_{k}")
            scene["facial_expression"] = st.text_input("Facial expression", scene["facial_expression"], key=f"expression_{k}")
            scene["lighting_and_mood"] = st.text_input("Lighting and mood", scene["lighting_and_mood"], key=f"light_{k}")
            scene["continuity_from_previous_scene"] = st.text_area("Continuity from previous scene", scene["continuity_from_previous_scene"], key=f"continuity_{k}")
            lock = "; ".join(f'{c["name"]}: {c["appearance"]}' for c in draft["characters"] if c["name"] in scene["visible_characters"])
            if not lock:
                lock = "No clearly identified character; use environment and object-focused storytelling."
            image_default = (f'{draft["style"]}, {draft["aspect_ratio"]}. Visual action: {scene["script_beat"]}. '
                f'Location: {scene["location"]}. Visible characters only: {lock}. Shot: {scene["shot_type"]}. '
                f'Expression: {scene["facial_expression"]}. Lighting: {scene["lighting_and_mood"]}. '
                f'Continuity: {scene["continuity_from_previous_scene"]}. Master direction: {draft["overall_direction"]}')
            video_default = (f'Animate in {draft["style"]}, {draft["aspect_ratio"]}. Action: {scene["character_action"]}. '
                f'Camera: {scene["camera_direction"]}. Speaker: {scene["speaker"] or "Narrator / no visible dialogue"}. '
                'Show natural lip movement only for the speaking character. Preserve character identity, costume, props, location and screen direction. '
                'Use subtle breathing, blinking and purposeful movement; no morphing, extra limbs, flicker or sudden transitions.')
            scene["image_prompt"] = st.text_area("Image generation prompt (scene-specific)", scene.get("image_prompt") or image_default, height=180, key=f"image_{k}")
            scene["video_animation_prompt"] = st.text_area("Image-to-video animation prompt", scene.get("video_animation_prompt") or video_default, height=140, key=f"video_{k}")
            scene["character_appearances"] = [f'{c["name"]}: {c["appearance"]}' for c in draft["characters"] if c["name"] in scene["visible_characters"]]
    st.subheader("5. Export")
    export_data = json.dumps(draft, ensure_ascii=False, indent=2)
    st.download_button("⬇️ Download cinematic storyboard JSON", data=export_data,
        file_name="indian_anime_drama_storyboard.json", mime="application/json", use_container_width=True)
    st.success(f"{n} scene(s) ready. Check each scene and export the JSON.")

st.divider()
st.caption("Starter build • This version creates editable storyboard and prompt drafts only. AI image, voice and video generation integrations are not enabled yet.")
