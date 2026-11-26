# KAVACH Website + Live Webcam Integration

This ZIP replaces the Hero's empty decorative panel with a live webcam feed and YOLO detection overlay. The Python backend streams MJPEG. **Pan-tilt/servo tracking is intentionally omitted.** The backend is monitoring-only: the ultrasonic decision-engine/hardware activation has not been connected in this integration.

## 1) Put YOLO weights in place
Copy your trained model file to:
`backend/models/best.pt`
(or set `KAVACH_MODEL` to the model's full path).

## 2) Start Python backend (Windows PowerShell)
Open PowerShell in the `avach_HTI` folder:
```powershell
cd backend
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
uvicorn backend_server:app --host 0.0.0.0 --port 8000
```
Keep this terminal running. If camera 0 is wrong, stop server, then set `$env:KAVACH_CAMERA="1"` (or another index) before launching it.

Check `http://localhost:8000/status` and `http://localhost:8000/video_feed`.

## 3) Start website
Open another PowerShell in the `avach_HTI` folder:
```powershell
npm install
npm run dev
```
Visit `http://localhost:3000`.

The Hero section's visual panel now renders the live monitor. The component defaults to backend URL `http://localhost:8000`. If needed, create `.env.local` in `avach_HTI`:
```
NEXT_PUBLIC_KAVACH_API_URL=http://localhost:8000
```
Then restart `npm run dev`.

## Notes
- The camera is opened by the Python backend; the browser only displays the stream.
- This is intended for local development on the machine connected to the webcam.
- The website does not control the repeller hardware in this ZIP. No servo module was added.
- If PyTorch/Ultralytics installation fails, use Python 3.10 or 3.11 and install a PyTorch build appropriate for your hardware before installing the remaining requirements.
