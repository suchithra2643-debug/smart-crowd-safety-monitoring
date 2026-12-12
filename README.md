# Smart Crowd Safety Monitoring and Risk Prediction System

A Python + OpenCV + YOLOv8n demonstration that detects visible people in video frames, estimates a frame-level crowd count, assigns transparent density/risk indicators, and stores observations in SQLite.

> **Safety note:** This is an academic prototype, not a certified life-safety system. It does not predict disasters, measure crowd pressure, identify unique people, or replace venue safety procedures and trained staff. Risk levels are heuristic indicators and require local calibration.

## Features

- Person detection using the lightweight YOLOv8n model (COCO person class).
- Uploaded CCTV/video analysis (MP4, AVI, MOV, MKV).
- Local webcam demonstration.
- Crowd density categories: Low, Medium, High, Critical.
- Explainable risk score using occupancy ratio and short-term count growth.
- SQLite monitoring history and CSV export.
- Synthetic sample observations for dashboard demonstration.
- Unit tests for the risk assessment rules.

## Laptop compatibility

Designed to run on CPU. A dedicated NVIDIA GPU is not required. On an 8 GB RAM laptop, close unnecessary applications, use a small video, and set the frame sampling interval to 3–5. First use downloads `yolov8n.pt` automatically, so an internet connection is required once.

## Requirements

- Windows 10/11, macOS or Linux
- Python 3.10 or 3.11 recommended
- Internet connection for installing packages and downloading the model on first run
- Webcam is optional; uploaded video works without one

## Setup (Windows PowerShell)

1. Extract the ZIP.
2. Open the extracted project folder in VS Code.
3. Open Terminal in that folder.
4. Create a virtual environment:

```powershell
py -3.11 -m venv .venv
```

5. Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

6. Upgrade pip and install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

7. Start the dashboard:

```powershell
streamlit run app.py
```

The browser should open automatically at `http://localhost:8501`.

## How to use

1. Select **Video analysis**.
2. Upload a short video containing people.
3. Set detection confidence and capacity threshold in the sidebar.
4. Select how many frames to skip (3 is a reasonable CPU-friendly starting point).
5. Click **Start video analysis**.
6. View the annotated video frames, people count, density, risk level and score.
7. Open **History & reports** to review observations or download CSV.
8. Use **Load demonstration dataset** to view the included synthetic dataset.

## Project structure

```text
smart_crowd_safety_monitoring/
├── app.py
├── config.json
├── requirements.txt
├── README.md
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── detector.py
│   ├── risk_engine.py
│   ├── database.py
│   └── reporting.py
├── data/
│   ├── sample_crowd_observations.csv
│   └── README.md
├── scripts/
│   └── generate_sample_data.py
├── tests/
│   └── test_risk_engine.py
└── docs/
    ├── SYSTEM_OVERVIEW.md
    └── DATASET_CARD.md
```

The SQLite database is created automatically in `data/crowd_safety.db` when the app runs. The YOLO model file is downloaded by Ultralytics to its model cache; it is not duplicated in the Git repository.

## Dataset

The included CSV is **synthetic demonstration data** for exploring the dashboard and report format. It is not used to train YOLO and must not be represented as real-world CCTV observations. YOLOv8n uses pretrained COCO weights; this project performs inference and does not train a custom model.

If you later want to train a venue-specific model, collect and annotate a properly licensed, consented dataset and create a separate training pipeline.

## Tests

```powershell
pytest -q
```

## GitHub upload

1. Create a new empty repository on GitHub.
2. Give it the name `smart-crowd-safety-monitoring`.
3. Do not initialize it with another README if you plan to push this folder as-is.
4. In the project folder terminal, run:

```powershell
git init
git add .
git commit -m "Initial commit: smart crowd safety monitoring system"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/smart-crowd-safety-monitoring.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Never commit private CCTV footage, credentials, `.venv`, model cache files, or personal data.

## Troubleshooting

- **`py` not found:** install Python 3.10/3.11 and enable “Add Python to PATH”.
- **PowerShell activation blocked:** use the process-scoped command shown above.
- **Model download fails:** check internet access, then rerun the app.
- **Slow processing:** increase frame stride to 5 or 8; use shorter/lower-resolution clips.
- **Webcam unavailable:** close other camera apps, check Windows camera permissions, or use video upload.
- **No detections:** try a clearer clip, lower confidence slightly, and ensure people are visible.

## License

This starter project is provided for educational use. Check the licenses and terms of the dependencies and pretrained model before redistribution or commercial use.
