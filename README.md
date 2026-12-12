# AirType AI — Virtual On-Screen Keyboard

A real-time, touchless virtual on-screen keyboard powered by **Computer Vision** and **Hand Landmark Detection**. Users can type in mid-air using only a standard webcam—pointing with the index finger to hover over keys and pinching the index finger and thumb together to click.

Developed as Final Project #6 (**Virtual On-Screen Keyboard Typing**) for the **Route Academy AI & Machine Learning Program**.

---

## Live Demo

- **Streamlit Community Cloud:** *(https://touchless-virtual-keyboard-fbtyw3vyx7pt52mqkwacqt.streamlit.app/)*

---

## Key Features

- **Real-Time 21-Point Hand Tracking:** Uses Google's MediaPipe `HandLandmarker` model in `VIDEO` mode for low-latency tracking.
- **Scale-Invariant Pinch Detection:** Normalizes the index-to-thumb distance against the palm reference size (`Wrist` to `Index MCP`), ensuring reliable clicking regardless of how close or far the hand is from the camera.
- **Reliable Hover vs. Click Separation:** Combines **Rising Edge Detection** (triggers only on the moment of pinch) with an adjustable **Cooldown Timer** to prevent accidental repeated keystrokes.
- **Interactive Calibration Lab:** Built-in Streamlit sidebar controls for pinch sensitivity, click cooldown, key dimensions, glass opacity, camera selection, and detection/tracking confidence thresholds.
- **Modern Glassmorphism Interface:** Semi-transparent keyboard overlay with 4 neon themes (`Cyber Cyan`, `Emerald Matrix`, `Royal Neon`, `Amber Gold`), live FPS/pinch telemetry, key-press flash feedback, and `.txt` export.

---

## Dataset & Pretrained Model

- **Dataset:** No custom training dataset is required for this task.
- **Model:** Pretrained **MediaPipe Hand Landmarker** (`hand_landmarker.task`), which detects 21 3D hand-knuckle coordinates in real time.

---

## Project Structure

```text
Virtual-Keyboard/
├── app.py                    # Main Streamlit web application & UI
├── virtual_keyboard.py       # Standalone OpenCV desktop script
├── hand_landmarker.task      # Pretrained MediaPipe Hand Landmarker model
├── requirements.txt          # Python dependencies
├── .gitignore                # Files & folders excluded from Git
└── README.md                 # Project documentation
```

---

## How to Run Locally

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Create and Activate a Virtual Environment
**Windows (CMD / PowerShell):**
```bash
python -m venv my_venv
my_venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv my_venv
source my_venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Ensure the Model File Is Present
Make sure `hand_landmarker.task` is located in the root directory of the project (next to `app.py`).

### 5. Run the Application
**Option A — Streamlit Web Interface (Recommended):**
```bash
streamlit run app.py
```

**Option B — Standalone OpenCV Window:**
```bash
python virtual_keyboard.py
```
*(Press `ctr + c` to close the OpenCV window.)*

---

## How to Use

1. Click **Start Camera** in the Streamlit app.
2. Point your **index finger** (Landmark `#8`) at any key on the on-screen keyboard—the key will highlight to confirm hover.
3. Pinch your **index finger and thumb** (Landmarks `#8` & `#4`) together to type the selected key.
4. Use `SPACE`, `DEL`, and `CLR` on the bottom row to edit text, or click **Save .TXT** to download your output.
5. Adjust the **Calibration Lab** sliders in the sidebar if your room lighting or camera distance changes.

---

## Tech Stack

- **Python 3.10+**
- **OpenCV** (`opencv-python`) — Webcam capture, frame processing, and transparent overlay rendering
- **MediaPipe** (`mediapipe`) — Real-time hand landmark detection
- **NumPy** (`numpy`) — Array operations
- **Streamlit** (`streamlit`) — Interactive web interface and live controls

---

## Team Contributions

| Team Member | Role & Contributions |
| :--- | :--- |
| **Yousef Khaled Madin** | Hand landmark detection pipeline, scale-invariant pinch logic, and OpenCV prototype and Streamlit web application (`app.py`), UI/UX design, and Calibration Lab controls |

| **Mohamed said ElBORAY** | Testing, latency optimization, documentation (`README.md`), and GitHub deployment |

