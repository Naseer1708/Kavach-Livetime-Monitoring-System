# KAVACH – AI-Powered Animal Detection & Live Monitoring Web Application

KAVACH is an AI-powered web application designed to support intelligent agricultural monitoring through real-time animal detection using computer vision and deep learning. The application integrates a live webcam feed with a YOLO-based detection model to identify and monitor animals in real time.

The platform provides a visual monitoring interface that displays live video, detected animals, bounding boxes, and detection information, helping users monitor animal activity through an interactive web interface.

## Features

- **Live Webcam Monitoring** – Real-time video streaming through the web application.
- **AI-Based Animal Detection** – Detects animals using a trained YOLOv8 model.
- **14 Animal Classes** – Recognizes 14 different animal categories.
- **Bounding Box Visualization** – Displays detected animals with bounding boxes.
- **Real-Time Detection Updates** – Dynamically updates detection information.
- **Web-Based Interface** – Interactive dashboard built using modern web technologies.
- **Backend Integration** – Python-based backend for video processing and AI inference.
- **API Integration** – Backend endpoints for video streaming and detection status.

## Animal Detection Classes

The KAVACH AI model is trained to recognize the following 14 animal classes:

| Class ID | Animal |
|---|---|
| 0 | Giraffe |
| 1 | Tiger |
| 2 | Bear |
| 3 | Lion |
| 4 | Elephant |
| 5 | Deer |
| 6 | Wolf |
| 7 | Bull |
| 8 | Monkey |
| 9 | Leopard |
| 10 | Rhinoceros |
| 11 | Cow |
| 12 | Wild Boar |
| 13 | Goat |

## AI Model

KAVACH utilizes the **Ultralytics YOLOv8 (You Only Look Once) object detection architecture** for real-time animal detection.

The model processes incoming webcam frames, detects animal instances, predicts their classes, and generates bounding boxes and confidence scores.

### Model Information

| Parameter | Details |
|---|---|
| Model Architecture | YOLOv8 |
| Model Variant | YOLOv8m |
| Framework | Ultralytics |
| Task | Object Detection |
| Number of Classes | 14 |
| Input | Live Webcam Frames |
| Output | Bounding Boxes, Class Labels, Confidence Scores |

## Model Performance

The trained models were evaluated using standard object detection metrics.

### YOLOv8s Results

| Metric | Value |
|---|---:|
| Precision | 88.7% |
| Recall | 79.5% |
| mAP@50 | 84.7% |
| Inference Time | 9.2 ms |

### YOLOv8m Results

| Metric | Value |
|---|---:|
| Precision | 88.3% |
| Recall | 80.4% |
| mAP@50 | 86.6% |
| Inference Time | 30.1 ms |

### Model Comparison

| Metric | YOLOv8s | YOLOv8m |
|---|---:|---:|
| Precision | 88.7% | 88.3% |
| Recall | 79.5% | 80.4% |
| mAP@50 | 84.7% | 86.6% |
| Inference Time | 9.2 ms | 30.1 ms |

YOLOv8m achieved a higher mAP@50 and recall compared with YOLOv8s, indicating improved detection performance in the evaluated dataset. YOLOv8s offered lower inference latency, while YOLOv8m provided better overall detection performance.

## System Architecture

```mermaid
flowchart TD
    A[Webcam] --> B[Video Capture]
    B --> C[Python Backend]
    C --> D[YOLOv8 Animal Detection]
    D --> E[Detection Processing]
    E --> F[Bounding Boxes and Labels]
    F --> G[Live Video Stream]
    G --> H[KAVACH Web Interface]
```

## Technology Stack

### Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS

### Backend

- Python
- FastAPI
- OpenCV
- Uvicorn

### AI & Computer Vision

- Ultralytics YOLOv8
- PyTorch
- OpenCV

## Application Workflow

1. The webcam captures real-time video frames.
2. The backend receives and processes the video stream.
3. YOLOv8 performs animal detection on the frames.
4. Detected animals are identified among the 14 trained classes.
5. Bounding boxes and detection labels are generated.
6. The processed video feed is streamed to the frontend.
7. The KAVACH web application displays the live monitoring feed.

## Project Structure

```text
KAVACH/
│
├── app/
├── components/
│   └── kavach/
│       ├── hero-section.tsx
│       ├── live-monitor.tsx
│       └── ...
│
├── backend/
│   ├── models/
│   │   └── best.pt
│   ├── requirements.txt
│   └── ...
│
├── backend_server.py
├── public/
├── hooks/
├── lib/
├── styles/
├── package.json
├── tsconfig.json
└── README.md
```

## Running the Application

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
```

Start the backend server from the project root:

```bash
uvicorn backend
