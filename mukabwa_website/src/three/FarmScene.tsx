import { useRef, useMemo } from 'react'
import { useFrame } from '@react-three/fiber'
import { Sphere, MeshDistortMaterial, Float } from '@react-three/drei'
import * as THREE from 'three'

function FloatingOrb({ position, scale, speed, color }: {
  position: [number, number, number]
  scale: number
  speed: number
  color: string
}) {
  const meshRef = useRef<THREE.Mesh>(null)

  useFrame((state) => {
    if (!meshRef.current) return
    meshRef.current.rotation.x = state.clock.elapsedTime * speed * 0.3
    meshRef.current.rotation.y = state.clock.elapsedTime * speed * 0.5
  })

  return (
    <Float speed={speed} rotationIntensity={0.4} floatIntensity={1.2}>
      <Sphere ref={meshRef} args={[scale, 32, 32]} position={position}>
        <MeshDistortMaterial
          color={color}
          distort={0.4}
          speed={2}
          roughness={0.1}
          metalness={0.2}
          transparent
          opacity={0.7}
        />
      </Sphere>
    </Float>
  )
}

function ParticleField() {
  const pointsRef = useRef<THREE.Points>(null)

  const { positions, colors } = useMemo(() => {
    const count = 600
    const pos = new Float32Array(count * 3)
    const col = new Float32Array(count * 3)
    const palette = [
      new THREE.Color('#2d6a4f'),
      new THREE.Color('#40916c'),
      new THREE.Color('#74c69d'),
      new THREE.Color('#92400e'),
      new THREE.Color('#fef9c3'),
    ]
    for (let i = 0; i < count; i++) {
      pos[i * 3]     = (Math.random() - 0.5) * 20
      pos[i * 3 + 1] = (Math.random() - 0.5) * 20
      pos[i * 3 + 2] = (Math.random() - 0.5) * 10 - 5
      const c = palette[Math.floor(Math.random() * palette.length)]
      col[i * 3]     = c.r
      col[i * 3 + 1] = c.g
      col[i * 3 + 2] = c.b
    }
    return { positions: pos, colors: col }
  }, [])

  useFrame((state) => {
    if (!pointsRef.current) return
    pointsRef.current.rotation.y = state.clock.elapsedTime * 0.04
    pointsRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.02) * 0.05
  })

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[positions, 3]} />
        <bufferAttribute attach="attributes-color" args={[colors, 3]} />
      </bufferGeometry>
      <pointsMaterial size={0.04} vertexColors transparent opacity={0.6} sizeAttenuation />
    </points>
  )
}

function GroundRing() {
  const ringRef = useRef<THREE.Mesh>(null)

  useFrame((state) => {
    if (!ringRef.current) return
    ringRef.current.rotation.z = state.clock.elapsedTime * 0.1
  })

  return (
    <mesh ref={ringRef} position={[0, -3, -2]} rotation={[-Math.PI / 2.5, 0, 0]}>
      <torusGeometry args={[4, 0.02, 2, 100]} />
      <meshBasicMaterial color="#2d6a4f" transparent opacity={0.3} />
    </mesh>
  )
}

export default function FarmScene() {
  return (
    <>
      <ambientLight intensity={0.4} />
      <pointLight position={[5, 5, 5]} intensity={1.2} color="#74c69d" />
      <pointLight position={[-5, -3, 2]} intensity={0.8} color="#92400e" />
      <pointLight position={[0, 8, -5]} intensity={0.6} color="#fef9c3" />

      <FloatingOrb position={[-2.5, 0.5, -3]} scale={1.2} speed={0.8} color="#2d6a4f" />
      <FloatingOrb position={[2.8, -0.8, -4]} scale={0.9} speed={1.1} color="#40916c" />
      <FloatingOrb position={[0.5, 1.8, -5]} scale={0.6} speed={1.4} color="#92400e" />
      <FloatingOrb position={[-1.2, -2, -3]} scale={0.5} speed={0.9} color="#74c69d" />
      <FloatingOrb position={[3.5, 1.5, -6]} scale={0.4} speed={1.6} color="#b45309" />

      <ParticleField />
      <GroundRing />
    </>
  )
}
