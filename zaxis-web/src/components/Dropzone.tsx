import { useCallback, useState } from 'react';
import { Upload, ImagePlus, Loader2 } from 'lucide-react';

interface DropzoneProps {
  onFileSelected: (file: File) => void;
  isUploading: boolean;
  previewUrl: string | null;
}

export default function Dropzone({ onFileSelected, isUploading, previewUrl }: DropzoneProps) {
  const [isDragOver, setIsDragOver] = useState(false);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(false);
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setIsDragOver(false);

      const file = e.dataTransfer.files[0];
      if (file && file.type.startsWith('image/')) {
        onFileSelected(file);
      }
    },
    [onFileSelected]
  );

  const handleFileInput = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) {
        onFileSelected(file);
      }
    },
    [onFileSelected]
  );

  return (
    <div className="dropzone-container">
      <div
        className={`dropzone ${isDragOver ? 'dropzone--active' : ''} ${isUploading ? 'dropzone--uploading' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => !isUploading && document.getElementById('file-input')?.click()}
      >
        <input
          id="file-input"
          type="file"
          accept="image/*"
          onChange={handleFileInput}
          style={{ display: 'none' }}
          disabled={isUploading}
        />

        {isUploading ? (
          <div className="dropzone-content">
            <Loader2 className="dropzone-icon spinning" size={48} />
            <h3 className="dropzone-title">Generating 3D Model…</h3>
            <p className="dropzone-subtitle">AI is sculpting your mesh. This takes 15–30s.</p>
          </div>
        ) : previewUrl ? (
          <div className="dropzone-content">
            <img src={previewUrl} alt="Preview" className="dropzone-preview" />
            <p className="dropzone-subtitle">Click or drop another image to replace</p>
          </div>
        ) : (
          <div className="dropzone-content">
            <div className="dropzone-icon-wrapper">
              <Upload className="dropzone-icon" size={32} />
              <ImagePlus className="dropzone-icon-secondary" size={20} />
            </div>
            <h3 className="dropzone-title">Drop your 2D image here</h3>
            <p className="dropzone-subtitle">PNG, JPG, or WEBP — we'll do the rest</p>
          </div>
        )}
      </div>
    </div>
  );
}
