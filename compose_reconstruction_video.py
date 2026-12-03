import os, glob, cv2
from PIL import Image, ImageDraw, ImageFont
import numpy as np

print("=== Composing Video with Animated Captions ===")

frames_dir = os.path.abspath("video_raw_frames")
frame_files = sorted(glob.glob(os.path.join(frames_dir, "frame_*.jpg")))

if not frame_files:
    print("No frames found in:", frames_dir)
    exit(1)

total_frames = len(frame_files)
print(f"Found {total_frames} frames to process.")

# Load a sample frame for sizing
sample = Image.open(frame_files[0])
width, height = sample.size

# Video writer
out_path = os.path.abspath("quad_reconstruction_tutorial.mp4")
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
fps = 15
video_writer = cv2.VideoWriter(out_path, fourcc, fps, (width, height))

try:
    font_step = ImageFont.truetype("arialbd.ttf", 15)
    font_title = ImageFont.truetype("arialbd.ttf", 22)
    font_desc = ImageFont.truetype("arial.ttf", 16)
except:
    font_step = ImageFont.load_default()
    font_title = font_step
    font_desc = font_step

def get_caption(f_idx):
    if f_idx < 25:
        return (
            "STEP 1 OF 5",
            "Courtyard Ground & Basketball Floor",
            "Building the 70m x 136m base ground plane with white court markings & border pavement."
        )
    elif f_idx < 55:
        return (
            "STEP 2 OF 5",
            "Main Hall & Ground Floor Colonnade (quadHall)",
            "Constructing the 158m long wall with 3 tiers of gothic windows & open arcade pillars."
        )
    elif f_idx < 85:
        return (
            "STEP 3 OF 5",
            "Reception Wing & Gothic Portals (quadReception)",
            "Adding the opposing 159m wing with pointed-arch entrance portals & matching window modules."
        )
    elif f_idx < 115:
        return (
            "STEP 4 OF 5",
            "Connecting Lobby Wing (quadLobby)",
            "Assembling the 103m side corridor wall to enclose the 3rd side of the quadrangle."
        )
    elif f_idx < 145:
        return (
            "STEP 5 OF 5",
            "Gothic Chapel Facade with Spire Pinnacles (quadChapel)",
            "Erecting the cathedral end-wall with stone spires, buttresses, and traceries."
        )
    else:
        return (
            "COMPLETE RECONSTRUCTION",
            "The Finished Collegiate Gothic Quadrangle",
            "All 5 modular architectural assets assembled exactly as built in Quad.blend."
        )

print("Adding caption overlays to each frame...")

for i, fpath in enumerate(frame_files):
    img = Image.open(fpath).convert("RGBA")
    
    # Create semi-transparent overlay
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    step_text, title_text, desc_text = get_caption(i)
    
    # Bottom banner card
    card_h = 105
    card_y = height - card_h - 15
    card_margin = 25
    draw.rounded_rectangle(
        [card_margin, card_y, width - card_margin, card_y + card_h],
        radius=12,
        fill=(15, 20, 30, 220),
        outline=(255, 255, 255, 35),
        width=1
    )
    
    # Step Pill Badge
    pill_w = 120 if "COMPLETE" not in step_text else 220
    draw.rounded_rectangle(
        [card_margin + 16, card_y + 14, card_margin + 16 + pill_w, card_y + 36],
        radius=5,
        fill=(234, 88, 12, 240) if "COMPLETE" not in step_text else (34, 197, 94, 240)
    )
    draw.text((card_margin + 24, card_y + 16), step_text, fill=(255, 255, 255, 255), font=font_step)
    
    # Title
    draw.text((card_margin + 28 + pill_w, card_y + 13), title_text, fill=(248, 250, 252, 255), font=font_title)
    
    # Description
    draw.text((card_margin + 18, card_y + 48), desc_text, fill=(203, 213, 225, 255), font=font_desc)
    
    # Progress line inside banner
    progress_w = int((width - 2 * card_margin - 32) * ((i + 1) / total_frames))
    draw.rectangle(
        [card_margin + 16, card_y + card_h - 10, width - card_margin - 16, card_y + card_h - 8],
        fill=(255, 255, 255, 40)
    )
    draw.rectangle(
        [card_margin + 16, card_y + card_h - 10, card_margin + 16 + progress_w, card_y + card_h - 8],
        fill=(249, 115, 22, 255)
    )
    
    # Composite
    final_img = Image.alpha_composite(img, overlay).convert("RGB")
    
    # Convert PIL to OpenCV BGR
    frame_cv = cv2.cvtColor(np.array(final_img), cv2.COLOR_RGB2BGR)
    video_writer.write(frame_cv)

video_writer.release()
print("Video generated successfully at:", out_path)
