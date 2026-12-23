# ⚡ Z-Axis — AI 2D to 3D Converter

Z-Axis is a high-performance, full-stack application that transforms standard 2D images into interactive 3D models (`.glb` meshes) using Artificial Intelligence. 

It features a headless **FastAPI backend** for heavy AI processing and a **React + Vite frontend** powered by Three.js for a seamless, interactive 3D viewport.

---

## ✨ Features

- **Automated Background Removal**: Uses `rembg` (U-2-Net) to clean raw images before mesh generation.
- **AI Mesh Generation**: Seamless integration with **TripoSR** via Hugging Face Spaces Gradio API (100% Free).
- **Interactive 3D Viewport**: Built with React Three Fiber (`@react-three/fiber`) and Drei.
- **Studio Controls**: Toggle wireframe mode, auto-rotation, and dynamic HDRI environments (Studio, Sunset, Neon City) in real-time.
- **Auto-Centering**: Dynamically calculates bounds to perfectly frame AI-generated meshes regardless of origin offsets.

---

## 🏗️ Architecture

### 1. The Backend (`FastAPI`)
- Exposes a REST API (`POST /api/v1/generate-mesh`) that handles `multipart/form-data` image uploads.
- Routes the image through background removal.
- Interfaces with the Hugging Face Gradio API to offload GPU-intensive TripoSR generation.
- Returns a raw `.glb` binary blob back to the client.

### 2. The Frontend (`React + Vite`)
- Modern drag-and-drop UI built with standard CSS glassmorphism.
- Maintains upload state and handles the backend fetch lifecycle.
- Uses `@react-three/drei`'s `<useGLTF>` hook to parse and render the binary blob instantly inside a WebGL `<Canvas>`.

---

## 🚀 Quick Start (Local Development)

You need two terminal windows to run Z-Axis locally: one for the backend, one for the frontend.

### Terminal 1: Start the Backend (FastAPI)
```bash
# Clone the repo
git clone https://github.com/Praneethe358/Z-Axis.git
cd Z-Axis

# Create a virtual environment and install requirements
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create an .env file
cp .env.example .env

# Run the Uvicorn server
uvicorn main:app --reload
```
> *Backend runs on `http://127.0.0.1:8000`*

### Terminal 2: Start the Frontend (Vite)
```bash
# Move into the web directory
cd zaxis-web

# Install dependencies
npm install

# Start the dev server
npm run dev
```
> *Frontend runs on `http://localhost:5173`*

---

## 🔑 Environment Variables

The backend requires an `.env` file in the root directory. Z-Axis is configured to use Hugging Face Spaces for free inference by default.

```env
# Hugging Face (Free — uses HF Spaces Gradio API)
HF_API_TOKEN=your_huggingface_token
HF_SPACE_ID=stabilityai/TripoSR
```

---

## 🛠️ Tech Stack

**Frontend:**
- React 18 + TypeScript + Vite
- Three.js + React Three Fiber (R3F)
- @react-three/drei
- Lucide React (Icons)
- Vanilla CSS (Glassmorphism & Layout)

**Backend:**
- Python 3.12
- FastAPI + Uvicorn
- rembg + onnxruntime (Background Matting)
- gradio_client (HF Spaces API)
- trimesh (Fallback Generation)

---

## 📜 License
MIT License

## Maintenance

See the [project guide](docs/PROJECT_STATUS.md) for architecture, deployment checks, troubleshooting and the next validation step. Run `make help` for local commands.
