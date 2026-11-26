# KAVACH Webcam Backend

This backend streams a webcam through MJPEG and runs YOLO detection on frames. Servo/pan-tilt logic is not included. This integration does not activate the ultrasonic hardware; it is a web monitoring integration only.

## Model
Copy your trained `best.pt` to `backend/models/best.pt`, or set the `KAVACH_MODEL` environment variable to its full path.

## Start (Windows PowerShell)
```powershell
cd backend
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
uvicorn backend_server:app --host 0.0.0.0 --port 8000
```

For a newer Python version, substitute the venv command as needed. Ultralytics/PyTorch compatibility may vary by Python version.

## Webcam selection
If camera 0 is not the webcam you want, set `$env:KAVACH_CAMERA="1"` before running uvicorn.

## Model path
```powershell
$env:KAVACH_MODEL="C:\path\to\best.pt"
```

Backend status: `http://localhost:8000/status`
MJPEG stream: `http://localhost:8000/video_feed`
