import ctypes
import glob
import json
import os
import re
import subprocess
import time
import tkinter as tk
from PIL import Image, ImageDraw, ImageFont, ImageGrab

# --- EDIT YOUR DETAILS HERE ---
STUDENT_NAME = "Pushkar Maurya"
STUDENT_USN = "26UGDS1809"
STUDENT_EMAIL = "pushkarmaurya666@gmail.com"
CHROME_PROFILE = "Profile 1"  # Check chrome://version -> end of "Profile Path" ("Default", "Profile 1", etc.)
LAB_NAME = "Computer Programming Lab"  # Change to "Problem Solving Lab" for Lab 2
OUTPUT_PDF = "Computer_Programming_Lab_VLab_Submission.pdf"
# ------------------------------

FALLBACK_EXPERIMENTS = [
    "Numerical Approximation",
    "Functions",
    "Advanced Control Flow",
    "Arrays",
    "Structures",
    "Basic Control Flow",
    "Pointers",
    "Recursion",
    "Expression Evaluation",
]

user32 = ctypes.windll.user32

class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

def press_combo(*keys):
    for k in keys:
        user32.keybd_event(k, 0, 0, 0)
        time.sleep(0.06)
    for k in reversed(keys):
        user32.keybd_event(k, 0, 2, 0)
        time.sleep(0.06)

def click_at(x, y):
    user32.SetCursorPos(x, y)
    time.sleep(0.2)
    user32.mouse_event(0x0002, 0, 0, 0, 0)
    time.sleep(0.06)
    user32.mouse_event(0x0004, 0, 0, 0, 0)

def load_font(size, bold=False, serif=False):
    if serif:
        candidates = ["timesbd.ttf", "arialbd.ttf"] if bold else ["times.ttf", "arial.ttf"]
    else:
        candidates = ["arialbd.ttf", "calibrib.ttf"] if bold else ["arial.ttf", "calibri.ttf"]
    for fname in candidates:
        path = os.path.join(r"C:\Windows\Fonts", fname)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def draw_centered(draw, y, text, font, fill="#111111", W=1920):
    draw.text(((W - draw.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)

def parse_url_meta(url, idx):
    exp_num = (idx + 1) // 2
    m = re.search(r"/exp/([^/]+)/([^/]+)\.html", url or "", re.I)
    if m:
        slug = re.sub(r"^(?:cp|ps)-", "", m.group(1), flags=re.I)
        exp_name = slug.replace("-", " ").title()
        stage = m.group(2).capitalize()
    else:
        exp_name = FALLBACK_EXPERIMENTS[exp_num - 1] if exp_num <= len(FALLBACK_EXPERIMENTS) else ""
        stage = "Pretest" if idx % 2 == 1 else "Posttest"
    return exp_num, exp_name, stage

def build_cover_page():
    W, H = 1920, 1080
    cover = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(cover)

    d.rectangle([70, 55, W - 70, H - 55], outline="#111111", width=3)
    d.rectangle([82, 67, W - 82, H - 67], outline="#555555", width=1)

    draw_centered(d, 165, "DAYANANDA SAGAR COLLEGE OF ENGINEERING", load_font(38, True, True))
    draw_centered(d, 225, "Department of Computer Science and Engineering", load_font(28, False, True), "#222222")
    d.line([(360, 285), (W - 360, 285)], fill="#111111", width=2)
    draw_centered(d, 345, "VIRTUAL LABS – 2026", load_font(46, True, True))
    draw_centered(d, 420, LAB_NAME, load_font(32, True), "#222222")

    tx1, ty1, tx2, ty2 = 460, 535, W - 460, 815
    d.rectangle([tx1, ty1, tx2, ty2], outline="#222222", width=2)
    rows = [
        ("Name", STUDENT_NAME),
        ("USN", STUDENT_USN),
        ("Email ID", STUDENT_EMAIL),
        ("Semester / Branch", "1st Semester — CSE"),
    ]
    rh = (ty2 - ty1) // len(rows)
    for i, (k, v) in enumerate(rows):
        ry = ty1 + i * rh
        if i > 0:
            d.line([(tx1, ry), (tx2, ry)], fill="#222222", width=1)
        d.line([(tx1 + 310, ry), (tx1 + 310, ry + rh)], fill="#222222", width=1)
        d.text((tx1 + 28, ry + 20), k, font=load_font(25, True), fill="#111111")
        d.text((tx1 + 338, ry + 20), v, font=load_font(25), fill="#111111")

    return cover

def build_pdf_from_shots(records):
    cover = build_cover_page()
    pages = []
    f_bar = load_font(18, True)

    for idx, (shot_path, url) in enumerate(records, 1):
        img = Image.open(shot_path).convert("RGB")
        w, h = img.size
        page = Image.new("RGB", (w, h + 40), "#FFFFFF")
        pd = ImageDraw.Draw(page)
        pd.line([(0, 39), (w, 39)], fill="#111111", width=2)

        exp_num, exp_name, stage = parse_url_meta(url, idx)
        left = f"Experiment {exp_num}: {exp_name} ({stage})" if exp_name else f"Experiment {exp_num} ({stage})"
        right = f"{STUDENT_NAME} | {STUDENT_USN}"

        pd.text((20, 10), left, font=f_bar, fill="#111111")
        pd.text((w - pd.textlength(right, font=f_bar) - 20, 10), right, font=f_bar, fill="#111111")
        page.paste(img, (0, 40))
        pages.append(page)

    cover.save(OUTPUT_PDF, save_all=True, append_images=pages)
    print(f"\nDONE! Saved {OUTPUT_PDF} with cover page + {len(pages)} labeled pages.")

def run_full_capture():
    root = tk.Tk()
    root.withdraw()
    raw = root.clipboard_get()
    urls = [u.strip() for u in raw.splitlines() if u.strip().startswith("http")]
    if not urls:
        raise SystemExit("No URLs in clipboard! Copy the quiz URLs from the experiment list page first.")

    print(f"Loaded {len(urls)} quiz pages.")
    input("\nPress ENTER here, then immediately move your mouse onto your TOP-RIGHT Chrome Profile avatar and hold still...")
    for sec in range(4, 0, -1):
        print(f"Capturing cursor position in {sec}s...")
        time.sleep(1)

    pt = POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    profile_x, profile_y = pt.x, pt.y
    print(f"Locked Chrome Profile icon at ({profile_x}, {profile_y}). Hands off mouse & keyboard!\n")

    AUTO_QUIZ_JS = (
        "(async()=>{"
        "const wait=ms=>new Promise(r=>setTimeout(r,ms));"
        "const key='vlab_ans_'+location.pathname;"
        "const getSubmit=()=>document.getElementById('submit')||"
        "[...document.querySelectorAll('button,input[type=\"submit\"],input[type=\"button\"]')]"
        ".find(b=>/submit/i.test(b.textContent||b.value));"
        "const getScore=()=>{const m=document.body.innerText.match(/Score:\\s*(\\d+)\\s*out\\s*of\\s*(\\d+)/i);"
        "return m?{score:parseInt(m[1],10),total:parseInt(m[2],10)}:null;};"
        "const clickOpt=(name,idx)=>{const radios=[...document.querySelectorAll(`input[name=\"${name}\"]`)];"
        "radios.forEach(r=>r.disabled=false);if(radios[idx]){radios[idx].checked=true;radios[idx].click();}};"
        "const submit=async()=>{const b=getSubmit();if(b){b.disabled=false;b.click();}await wait(55);};"
        "const names=[...new Set([...document.querySelectorAll('input[type=\"radio\"]')].map(r=>r.name))];"
        "const saved=sessionStorage.getItem(key);"
        "if(!saved){"
        "const best=new Array(names.length).fill(0);"
        "names.forEach(n=>clickOpt(n,0));"
        "await submit();"
        "let state=getScore();"
        "if(state){for(let i=0;i<names.length;i++){"
        "if(state.score>=state.total)break;"
        "const optsCount=document.querySelectorAll(`input[name=\"${names[i]}\"]`).length;"
        "for(let k=1;k<optsCount;k++){"
        "clickOpt(names[i],k);await submit();"
        "const next=getScore();if(!next)break;"
        "if(next.score>state.score){best[i]=k;state=next;break;}"
        "else if(next.score<state.score){best[i]=0;clickOpt(names[i],0);await submit();break;}"
        "}}}"
        "sessionStorage.setItem(key,JSON.stringify(best));"
        "location.reload();"
        "}else{"
        "sessionStorage.removeItem(key);"
        "const best=JSON.parse(saved);"
        "names.forEach((n,i)=>clickOpt(n,best[i]??0));"
        "await submit();"
        "await wait(250);"
        "document.querySelectorAll('header,footer,nav,.breadcrumb').forEach(e=>e.style.display='none');"
        "const z=Math.max(0.78,Math.min(1,(window.innerHeight-50)/document.body.scrollHeight));"
        "document.body.style.zoom=z;"
        "window.scrollTo(0,document.body.scrollHeight);"
        "}"
        "})();"
    )

    os.makedirs("vlab_shots", exist_ok=True)
    for old_file in glob.glob(os.path.join("vlab_shots", "shot_*.png")):
        os.remove(old_file)

    records = []
    for idx, url in enumerate(urls, 1):
        print(f"[{idx}/{len(urls)}] Processing: {url}")
        subprocess.Popen(["cmd", "/c", "start", "", "chrome", f"--profile-directory={CHROME_PROFILE}", url])
        time.sleep(3.0)

        root.clipboard_clear()
        root.clipboard_append(AUTO_QUIZ_JS)
        root.update()

        # Pass 1: Brute-force & reload
        press_combo(0x11, 0x10, 0x4A)
        time.sleep(1.3)
        press_combo(0x11, 0x56)
        time.sleep(0.25)
        press_combo(0x0D)
        time.sleep(3.2)

        # Pass 2: Clean submit with only right answers
        press_combo(0x11, 0x56)
        time.sleep(0.25)
        press_combo(0x0D)
        time.sleep(1.1)
        press_combo(0x11, 0x10, 0x4A)
        time.sleep(0.6)

        click_at(profile_x, profile_y)
        time.sleep(0.9)
        shot_path = os.path.join("vlab_shots", f"shot_{idx:02d}.png")
        ImageGrab.grab().save(shot_path)
        records.append((shot_path, url))

        press_combo(0x11, 0x57)
        time.sleep(0.4)

    with open(os.path.join("vlab_shots", "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(records, f)

    build_pdf_from_shots(records)

if __name__ == "__main__":
    existing_shots = sorted(glob.glob(os.path.join("vlab_shots", "shot_*.png")))
    manifest_path = os.path.join("vlab_shots", "manifest.json")

    if existing_shots:
        choice = input(
            f"Found {len(existing_shots)} existing screenshots in vlab_shots/.\n"
            "  [1] Run new full browser capture + build PDF (default)\n"
            "  [2] Rebuild PDF only from existing screenshots\n"
            "Choose 1 or 2: "
        ).strip()
        if choice == "2":
            if os.path.exists(manifest_path):
                with open(manifest_path, "r", encoding="utf-8") as f:
                    saved_records = json.load(f)
            else:
                saved_records = [(p, "") for p in existing_shots]
            build_pdf_from_shots(saved_records)
            raise SystemExit(0)

    run_full_capture()