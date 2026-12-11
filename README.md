# VLabs-Automator

A Python and injected-JavaScript workflow automation utility for completing repetitive college Virtual Labs quizzes, capturing Chrome profile-verified screenshots, and compiling a formatted multi-page submission PDF with a custom cover page.

## Features

- **Clipboard-Driven Batch Processing:** Reads a list of quiz URLs directly from the system clipboard (`tkinter`).
- **Two-Pass Quiz Workflow (`AUTO_QUIZ_JS`):**
  - **Pass 1:** Injects JavaScript via Chrome DevTools (`Ctrl + Shift + J`), evaluates option feedback against `Score: X out of Y`, saves the winning option indices in `sessionStorage`, and reloads the page.
  - **Pass 2:** Re-selects the stored answers cleanly in a single submit, hides page headers/footers/breadcrumbs, scales viewport zoom so the quiz fits cleanly, clicks your locked Chrome Profile avatar to display your name and email, and captures a timestamped screenshot (`PIL.ImageGrab`).
- **Automated PDF Report Generation (`Pillow`):**
  - Draws a bordered **DSCE Virtual Labs** cover page (`Name`, `USN`, `Email ID`, `Semester / Branch`).
  - Adds experiment number, title, and stage (`Pretest` / `Posttest`) headers parsed from each URL (`parse_url_meta`) above every screenshot and exports one combined PDF.
- **Rebuild Mode:** Saves screenshots and `manifest.json` inside `vlab_shots/` so you can regenerate the PDF later without re-running browser capture.

## Prerequisites

- **OS:** Windows (uses `ctypes.windll.user32` for keyboard/mouse events)
- **Browser:** Google Chrome signed into your student profile (`CHROME_PROFILE`)
- **Python:** Python 3.x with `Pillow` installed:

```powershell
pip install pillow
```

## Configuration

Update the constants at the top of `auto_vlabs.py` before running:

```python
STUDENT_NAME = "Pushkar Maurya"
STUDENT_USN = "26UGDS1809"
STUDENT_EMAIL = "pushkarmaurya666@gmail.com"
CHROME_PROFILE = "Profile 1"  # Check chrome://version -> end of "Profile Path"
LAB_NAME = "Computer Programming Lab"
OUTPUT_PDF = "Computer_Programming_Lab_VLab_Submission.pdf"
```

## Step-by-Step Usage

1. **Open the Virtual Labs webpages in Chrome:** Sign in to your Chrome profile and open the Virtual Labs experiment list / quiz pages you need to submit.
2. **Copy all webpage links from the browser console:** Open DevTools Console (`Ctrl + Shift + J`) on the experiment list page and run a console command to copy all quiz URLs (one `http...` URL per line) to your clipboard — for example:
   ```javascript
   copy([...document.querySelectorAll('a')].map(a => a.href).filter(u => /\/exp\/.*(pretest|posttest)\.html/i.test(u)).join('\n'))
   ```
3. **Run the Python script:**
   ```powershell
   python auto_vlabs.py
   ```
4. **Lock your Chrome Profile icon position:** When prompted in the terminal, press `Enter`, immediately hover your mouse cursor over your **top-right Chrome Profile avatar**, and hold still for the 4-second countdown.
5. **Hands off mouse & keyboard:** The script automatically processes each URL from the clipboard, captures `vlab_shots/shot_XX.png`, and builds the final submission PDF (`OUTPUT_PDF`).
6. **Rebuild PDF only (optional):** If `vlab_shots/` already has screenshots, running `python auto_vlabs.py` lets you choose `[2]` to regenerate the PDF from existing captures.

## Project Structure

- `auto_vlabs.py` — Main automation, screenshot capture, and PDF builder script.
- `vlab_shots/` — Generated screenshots (`shot_XX.png`) and URL mapping (`manifest.json`) created at runtime.
