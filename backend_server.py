# KAVACH webcam + YOLO MJPEG backend. No servo/tracking module is used.
import os, time, threading
from pathlib import Path
from typing import Any
import cv2
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parent
MODEL_PATH = Path(os.environ.get("KAVACH_MODEL", str(ROOT / "backend" / "models" / "best.pt")))
CAMERA_INDEX = int(os.environ.get("KAVACH_CAMERA", "0"))
CONF = float(os.environ.get("KAVACH_CONF", "0.50"))

app = FastAPI(title="KAVACH Live Camera")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
lock = threading.Lock()
frame_lock = threading.Lock()
latest_frame = None
status: dict[str, Any] = {"camera": False, "model_loaded": False, "detections": [], "message": "Initializing backend"}
stop_event = threading.Event()

try:
    from ultralytics import YOLO
    model = YOLO(str(MODEL_PATH)) if MODEL_PATH.exists() else None
except Exception as exc:
    model = None
    status["message"] = f"YOLO load error: {exc}"


def camera_worker():
    global latest_frame
    cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640); cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    if not cap.isOpened():
        status.update(camera=False, message=f"Unable to open camera index {CAMERA_INDEX}")
        return
    status.update(camera=True, model_loaded=model is not None, message="Camera streaming")
    while not stop_event.is_set():
        ok, frame = cap.read()
        if not ok: time.sleep(0.05); continue
        detections = []
        annotated = frame
        if model is not None:
            try:
                result = model.predict(frame, conf=CONF, imgsz=640, verbose=False)[0]
                annotated = result.plot()
                if result.boxes is not None:
                    for box in result.boxes:
                        cls_id = int(box.cls[0]); confidence = float(box.conf[0])
                        detections.append({"name": str(model.names[cls_id]), "confidence": confidence})
                status.update(model_loaded=True, detections=detections, message="AI detection running")
            except Exception as exc:
                status.update(model_loaded=True, detections=[], message=f"Inference error: {exc}")
        else:
            cv2.putText(annotated, "KAVACH: YOLO weights not found", (15, 35), cv2.FONT_HERSHEY_SIMPLEX, .65, (0, 180, 255), 2)
        with frame_lock: latest_frame = annotated
    cap.release(); status.update(camera=False, message="Camera stopped")

threading.Thread(target=camera_worker, daemon=True).start()

@app.get("/status")
def get_status():
    return dict(status)

@app.get("/video_feed")
def video_feed():
    def generate():
        while True:
            with frame_lock: frame = latest_frame.copy() if latest_frame is not None else None
            if frame is None:
                frame = __import__('numpy').zeros((480,640,3), dtype='uint8')
                cv2.putText(frame, "Waiting for webcam...", (180,240), cv2.FONT_HERSHEY_SIMPLEX, .8, (80,220,80), 2)
            ok, jpg = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
            if ok: yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg.tobytes() + b"\r\n"
            time.sleep(.03)
    return StreamingResponse(generate(), media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/")
def root(): return {"service":"KAVACH camera backend", "video":"/video_feed", "status":"/status"}
