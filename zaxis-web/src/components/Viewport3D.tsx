import { useState, useEffect } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Environment, useGLTF, Bounds } from '@react-three/drei';
import { Settings, Box, Sun, RotateCw } from 'lucide-react';
import * as THREE from 'three';

// Sub-component: Handles loading the model and applying wireframe materials
function Model({ url, wireframe }: { url: string; wireframe: boolean }) {
  const { scene } = useGLTF(url);

  // When the 'wireframe' state changes, we traverse the 3D mesh and update its material
  useEffect(() => {
    scene.traverse((child: any) => {
      if (child.isMesh && child.material) {
        // Create a clone of the material if we haven't already to avoid mutating shared references
        if (!child.userData.originalMaterial) {
          child.userData.originalMaterial = child.material.clone();
        }
        
        child.material.wireframe = wireframe;
        child.material.needsUpdate = true;
      }
    });
  }, [wireframe, scene]);

  return <primitive object={scene} />;
}

export default function Viewport3D({ modelUrl }: { modelUrl: string | null }) {
  // 🎛️ Studio Controls State
  const [wireframe, setWireframe] = useState(false);
  const [autoRotate, setAutoRotate] = useState(true);
  const [lighting, setLighting] = useState<'studio' | 'sunset' | 'city'>('studio');

  // Empty State
  if (!modelUrl) {
    return (
      <div className="viewport-container viewport-empty">
        <p>Your 3D model will appear here</p>
      </div>
    );
  }

  return (
    <div className="viewport-container">
      
      {/* 🎛️ Floating UI Control Panel */}
      <div className="studio-controls">
        <h3 className="studio-controls-title">
          <Settings size={14} /> Studio Controls
        </h3>
        
        {/* Toggle: Wireframe */}
        <label className="control-toggle">
          <span className="control-label">
            <Box size={16} className="icon-blue" /> Wireframe Mode
          </span>
          <input 
            type="checkbox" 
            className="control-checkbox"
            checked={wireframe} 
            onChange={(e) => setWireframe(e.target.checked)} 
          />
        </label>

        {/* Toggle: Auto-Rotate */}
        <label className="control-toggle">
          <span className="control-label">
            <RotateCw size={16} className="icon-purple" /> Auto-Rotate
          </span>
          <input 
            type="checkbox" 
            className="control-checkbox"
            checked={autoRotate} 
            onChange={(e) => setAutoRotate(e.target.checked)} 
          />
        </label>

        {/* Dropdown: Environment Lighting */}
        <label className="control-select-group">
          <span className="control-label">
            <Sun size={16} className="icon-yellow" /> Lighting
          </span>
          <select 
            className="control-select"
            value={lighting}
            onChange={(e) => setLighting(e.target.value as any)}
          >
            <option value="studio">Studio (Clean)</option>
            <option value="sunset">Sunset (Warm)</option>
            <option value="city">Neon City (Cool)</option>
          </select>
        </label>
      </div>

      {/* 🌌 3D Canvas */}
      <Canvas camera={{ position: [0, 0, 5], fov: 50 }}>
        {/* Dynamic Lighting */}
        <Environment preset={lighting} background={false} />
        <ambientLight intensity={0.4} />
        
        {/* Dynamic Controls */}
        <OrbitControls autoRotate={autoRotate} autoRotateSpeed={2.5} makeDefault />
        
        {/* Auto-Centering Wrapper */}
        <Bounds fit clip observe margin={1.2}>
          <Model url={modelUrl} wireframe={wireframe} />
        </Bounds>
      </Canvas>
    </div>
  );
}
