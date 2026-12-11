# VLabs-Automator

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white)
![Library](https://img.shields.io/badge/PDF%20%26%20Image-Pillow-4B8BBE?style=flat-square)

A Python and injected-JavaScript workflow automation utility for completing repetitive college Virtual Labs quizzes, capturing Chrome profile-verified screenshots, and compiling a formatted multi-page submission PDF with a custom cover page.

## Automation Workflow

```mermaid
flowchart LR
    A["Open Virtual Labs Page in Chrome"] --> B["Run Console Script to Copy URLs"]
    B --> C["Run auto_vlabs.py & Lock Profile Icon"]
    C --> D["Pass 1: Eval Score & Save to sessionStorage"]
    D --> E["Pass 2: Clean Submit, Zoom Fit & Profile Screenshot"]
    E --> F["Pillow: Generate Cover Page & Combined PDF"]
```

## Features

| Stage | Component | What It Does |
| :--- | :--- | :--- |
| **Input** | `tkinter` Clipboard | Loads all copied `http...` quiz URLs line-by-line |
| **Pass 1** | `AUTO_QUIZ_JS` + `sessionStorage` | Evaluates option feedback (`Score: X out of Y`), stores winning indices, and reloads |
| **Pass 2** | Win32 `ctypes` + `ImageGrab` | Re-submits cleanly, rescales zoom, clicks Chrome Profile avatar, and captures screenshot |
| **Export** | `Pillow` (`ImageDraw` / `ImageFont`) | Builds a bordered **DSCE Virtual Labs** cover page + experiment-labeled multi-page PDF |
| **Recovery** | `vlab_shots/manifest.json` | Option `[2]` rebuilds the PDF from saved screenshots without re-capturing |

## Prerequisites

- **OS:** Windows (`ctypes.windll.user32`)
- **Browser:** Google Chrome signed into your student profile (`CHROME_PROFILE`)
- **Python Package:**

```powershell
pip install pillow
```

## Configuration

Edit the student & lab constants at the top of `auto_vlabs.py`:

```python
STUDENT_NAME = "Pushkar Maurya"
STUDENT_USN = "26UGDS1809"
STUDENT_EMAIL = "pushkarmaurya666@gmail.com"
CHROME_PROFILE = "Profile 1"  # Check chrome://version -> end of "Profile Path"
LAB_NAME = "Computer Programming Lab"
OUTPUT_PDF = "Computer_Programming_Lab_VLab_Submission.pdf"
```

## Step-by-Step Usage

1. **Open the Virtual Labs experiment list page in Chrome:** Sign in to your Chrome profile and open the Virtual Labs course page listing all experiments (`/exp/...` links).
2. **Copy all Pretest & Posttest links from the browser console:** Open DevTools Console (`Ctrl + Shift + J`) on that page and run:
   ```javascript
   copy([...new Set([...document.querySelectorAll('a[href*="/exp/"]')].map(a => a.href.replace(/\/(index\.html)?$/, '')))].flatMap(u => [u + '/pretest.html', u + '/posttest.html']).join('\n'))
   ```
3. **Run the Python script:**
   ```powershell
   python auto_vlabs.py
   ```
4. **Lock your Chrome Profile icon position:** Press `Enter` in the terminal, immediately hover your mouse over your **top-right Chrome Profile avatar**, and hold still during the 4-second countdown.
5. **Let it run hands-off:** The script captures every quiz into `vlab_shots/shot_XX.png` and outputs the final combined PDF (`OUTPUT_PDF`).

> [!TIP]
> If you want to adjust cover-page text or rebuild the PDF later, re-run `python auto_vlabs.py` and select `[2]` to regenerate the PDF directly from existing `vlab_shots/` captures.
