import { useState, useCallback } from 'react';
import { Download, RotateCcw, Zap } from 'lucide-react';
import Dropzone from './components/Dropzone';
import Viewport3D from './components/Viewport3D';
import './App.css';

const API_URL = 'http://127.0.0.1:8000/api/v1/generate-mesh';

export default function App() {
  const [modelUrl, setModelUrl] = useState<string | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [modelBlob, setModelBlob] = useState<Blob | null>(null);

  const handleFileSelected = useCallback(async (file: File) => {
    setError(null);
    setIsUploading(true);

    // Create image preview
    const preview = URL.createObjectURL(file);
    setPreviewUrl(preview);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(API_URL, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errBody = await response.json().catch(() => ({}));
        throw new Error(errBody.detail || `Server error: ${response.status}`);
      }

      const blob = await response.blob();
      setModelBlob(blob);

      // Revoke old model URL if exists
      if (modelUrl) URL.revokeObjectURL(modelUrl);

      const url = URL.createObjectURL(blob);
      setModelUrl(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong');
    } finally {
      setIsUploading(false);
    }
  }, [modelUrl]);

  const handleDownload = useCallback(() => {
    if (!modelBlob) return;
    const link = document.createElement('a');
    link.href = URL.createObjectURL(modelBlob);
    link.download = `zaxis-model-${Date.now()}.glb`;
    link.click();
  }, [modelBlob]);

  const handleReset = useCallback(() => {
    if (modelUrl) URL.revokeObjectURL(modelUrl);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setModelUrl(null);
    setPreviewUrl(null);
    setModelBlob(null);
    setError(null);
  }, [modelUrl, previewUrl]);

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-logo">
          <Zap size={24} className="logo-icon" />
          <span className="logo-text">Z-Axis</span>
        </div>
        <p className="header-tagline">2D to 3D in seconds — powered by AI</p>
      </header>

      {/* Main Layout */}
      <main className="main">
        {/* Left Panel — Upload */}
        <aside className="panel panel--left">
          <Dropzone
            onFileSelected={handleFileSelected}
            isUploading={isUploading}
            previewUrl={previewUrl}
          />

          {error && (
            <div className="error-banner">
              <p>{error}</p>
            </div>
          )}

          {modelUrl && (
            <div className="actions">
              <button className="btn btn--primary" onClick={handleDownload}>
                <Download size={18} />
                Download .glb
              </button>
              <button className="btn btn--ghost" onClick={handleReset}>
                <RotateCcw size={18} />
                Reset
              </button>
            </div>
          )}
        </aside>

        {/* Right Panel — 3D Viewport */}
        <section className="panel panel--right">
          <Viewport3D modelUrl={modelUrl} />
        </section>
      </main>
    </div>
  );
}
