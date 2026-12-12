import cv2
from ultralytics import YOLO

class PersonDetector:
    """Lightweight YOLO person detector. COCO class 0 is 'person'."""
    def __init__(self, model_path="yolov8n.pt", confidence=0.35):
        self.model = YOLO(model_path)
        self.confidence = confidence

    def detect(self, frame):
        results = self.model.predict(
            source=frame,
            conf=self.confidence,
            classes=[0],
            imgsz=640,
            device="cpu",
            verbose=False
        )
        result = results[0]
        count = 0 if result.boxes is None else len(result.boxes)
        annotated = result.plot()
        return annotated, int(count)
