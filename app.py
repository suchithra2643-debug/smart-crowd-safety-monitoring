import os
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime
import tempfile
import cv2

from src.detector import PersonDetector
from src.risk_engine import assess_risk
from src.database import init_db, save_observation, fetch_observations
from src.reporting import build_csv_report

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.json"

st.set_page_config(page_title="Smart Crowd Safety", page_icon="🛡️", layout="wide")

@st.cache_resource
def load_detector(confidence: float):
    return PersonDetector(confidence=confidence)

def show_metrics(count, risk):
    a, b, c, d = st.columns(4)
    a.metric("People detected", count)
    b.metric("Density", risk["density"])
    c.metric("Risk level", risk["risk_level"])
    d.metric("Risk score", f'{risk["risk_score"]}/100')

def process_video(uploaded_file, confidence, frame_stride, capacity):
    suffix = Path(uploaded_file.name).suffix or ".mp4"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.getbuffer())
        video_path = tmp.name
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        st.error("Could not open this video. Try an MP4, AVI or MOV file.")
        return
    detector = load_detector(confidence)
    preview = st.empty()
    status = st.empty()
    chart_area = st.empty()
    counts = []
    frame_no = 0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    progress = st.progress(0)
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame_no += 1
            if frame_no % frame_stride != 0 and frame_no != 1:
                continue
            annotated, count = detector.detect(frame)
            previous = counts[-1] if counts else None
            risk = assess_risk(count, previous_count=previous, capacity=capacity)
            counts.append(count)
            preview.image(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=True)
            show_metrics(count, risk)
            status.info(risk["recommendation"])
            save_observation(count, risk)
            if total_frames:
                progress.progress(min(frame_no / total_frames, 1.0))
            if len(counts) > 1:
                chart_area.line_chart(pd.DataFrame({"People detected": counts}))
    finally:
        cap.release()
        try:
            os.unlink(video_path)
        except OSError:
            pass
    st.success(f"Video analysis complete. Analysed {len(counts)} sampled frames.")
    if counts:
        st.write("**Summary**")
        st.write(f"Peak detected count: **{max(counts)}** | Average sampled count: **{sum(counts)/len(counts):.1f}**")

def main():
    init_db()
    st.title("🛡️ Smart Crowd Safety Monitoring and Risk Prediction System")
    st.caption("Transforming crowd surveillance into intelligent safety insights through AI-driven human detection, real-time crowd analytics, and risk assessment.")
    with st.sidebar:
        st.header("Monitoring settings")
        confidence = st.slider("Detection confidence", 0.10, 0.90, 0.35, 0.05)
        capacity = st.number_input("Area capacity / reference threshold", min_value=5, max_value=5000, value=100, step=5)
        frame_stride = st.select_slider("Process every Nth video frame", options=[1, 2, 3, 4, 5, 8, 10], value=3)
        st.caption("Higher frame stride reduces CPU load.")
        st.divider()
        st.caption("First run downloads the small YOLOv8n model automatically. An internet connection is needed for this initial download.")

    tab1, tab2, tab3, tab4 = st.tabs(["Video analysis", "Webcam", "History & reports", "About"])

    with tab1:
        st.subheader("Analyse a CCTV/video recording")
        uploaded = st.file_uploader("Upload a video", type=["mp4", "avi", "mov", "mkv"])
        if uploaded and st.button("Start video analysis", type="primary"):
            process_video(uploaded, confidence, frame_stride, int(capacity))

    with tab2:
        st.subheader("Live webcam monitoring")
        st.warning("Webcam access is local to the computer running this Streamlit app. Stop the capture when finished.")
        run_cam = st.checkbox("Start webcam capture")
        if run_cam:
            detector = load_detector(confidence)
            cam_view = st.empty()
            metric_view = st.empty()
            message = st.empty()
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                st.error("Webcam could not be opened. Check camera permissions or use video upload.")
            else:
                stop = st.button("Stop webcam")
                previous = None
                while run_cam and not stop:
                    ok, frame = cap.read()
                    if not ok:
                        message.error("Unable to read from webcam.")
                        break
                    annotated, count = detector.detect(frame)
                    risk = assess_risk(count, previous_count=previous, capacity=int(capacity))
                    previous = count
                    cam_view.image(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=True)
                    with metric_view.container():
                        show_metrics(count, risk)
                    message.info(risk["recommendation"])
                    save_observation(count, risk)
                    # Streamlit reruns the script on interactions; limit capture loop for CPU safety.
                    if not run_cam:
                        break
                cap.release()

    with tab3:
        st.subheader("Monitoring history")
        rows = fetch_observations(limit=1000)
        if rows:
            df = pd.DataFrame(rows, columns=["Timestamp", "People", "Density", "Risk level", "Risk score"])
            st.dataframe(df, use_container_width=True)
            st.line_chart(df.set_index("Timestamp")[["People", "Risk score"]])
            st.download_button("Download history as CSV", build_csv_report(rows), "crowd_monitoring_report.csv", "text/csv")
        else:
            st.info("No observations yet. Run a video or webcam analysis to populate history.")
        if st.button("Load demonstration dataset"):
            demo = pd.read_csv(ROOT / "data" / "sample_crowd_observations.csv")
            st.dataframe(demo, use_container_width=True)
            st.caption("This is synthetic demonstration data, not real CCTV data.")

    with tab4:
        st.subheader("Project overview")
        st.markdown("""
        **Purpose:** demonstrate how computer vision can assist operators by estimating the number of visible people and flagging possible overcrowding.

        **Pipeline:** video frame → YOLO person detection → count → density/risk rules → dashboard and SQLite history.

        **Important limitations**
        - The system counts visible detections, not unique individuals. Occlusion, camera angle, lighting and image quality affect accuracy.
        - Risk levels are configurable heuristic indicators, not a trained or validated emergency prediction model.
        - It does not identify people, track identities, or replace trained safety personnel, official occupancy limits, alarms or emergency procedures.
        - Test with consent and avoid collecting identifiable footage unnecessarily.
        """)

if __name__ == "__main__":
    main()
