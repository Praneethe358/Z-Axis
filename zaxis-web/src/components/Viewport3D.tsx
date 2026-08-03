import { Suspense, useRef, useEffect } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Environment, useGLTF, Center, ContactShadows } from '@react-three/drei';
import * as THREE from 'three';

interface Viewport3DProps {
  modelUrl: string | null;
}

function Model({ url }: { url: string }) {
  const { scene } = useGLTF(url);
  const ref = useRef<THREE.Group>(null);

  useEffect(() => {
    if (ref.current) {
      // Auto-scale the model to fit the viewport
      const box = new THREE.Box3().setFromObject(ref.current);
      const size = box.getSize(new THREE.Vector3());
      const maxDim = Math.max(size.x, size.y, size.z);
      const scale = 2 / maxDim;
      ref.current.scale.setScalar(scale);

      // Center vertically
      const center = box.getCenter(new THREE.Vector3());
      ref.current.position.sub(center.multiplyScalar(scale));
    }
  }, [scene]);

  return <primitive ref={ref} object={scene} />;
}

function LoadingFallback() {
  return (
    <mesh>
      <boxGeometry args={[1, 1, 1]} />
      <meshStandardMaterial color="#6366f1" wireframe />
    </mesh>
  );
}

export default function Viewport3D({ modelUrl }: Viewport3DProps) {
  return (
    <div className="viewport-container">
      <Canvas
        camera={{ position: [0, 1.5, 4], fov: 45 }}
        gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }}
        style={{ background: 'transparent' }}
      >
        {/* Lighting */}
        <ambientLight intensity={0.4} />
        <directionalLight position={[5, 8, 5]} intensity={1.2} castShadow />
        <directionalLight position={[-5, 3, -5]} intensity={0.4} />

        <Suspense fallback={<LoadingFallback />}>
          {modelUrl ? (
            <Center>
              <Model url={modelUrl} />
            </Center>
          ) : (
            <mesh rotation={[0, 0, 0]}>
              <icosahedronGeometry args={[1, 1]} />
              <meshStandardMaterial
                color="#6366f1"
                wireframe
                transparent
                opacity={0.3}
              />
            </mesh>
          )}

          <ContactShadows
            position={[0, -1.5, 0]}
            opacity={0.4}
            scale={8}
            blur={2.5}
          />
          <Environment preset="studio" />
        </Suspense>

        <OrbitControls
          enablePan={true}
          enableZoom={true}
          enableRotate={true}
          autoRotate={!!modelUrl}
          autoRotateSpeed={1.5}
          minDistance={1.5}
          maxDistance={10}
        />
      </Canvas>

      {!modelUrl && (
        <div className="viewport-placeholder">
          <p>Your 3D model will appear here</p>
        </div>
      )}
    </div>
  );
}
