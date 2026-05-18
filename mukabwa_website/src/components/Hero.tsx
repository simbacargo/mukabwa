import { Suspense } from 'react'
import { Canvas } from '@react-three/fiber'
import { motion } from 'framer-motion'
import FarmScene from '../three/FarmScene'

function SceneFallback() {
  return (
    <div className="absolute inset-0 bg-gradient-to-br from-farm-dark via-farm-deep to-farm-dark" />
  )
}

export default function Hero() {
  return (
    <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
      <div className="absolute inset-0 z-0">
        <Suspense fallback={<SceneFallback />}>
          <Canvas
            camera={{ position: [0, 0, 8], fov: 55 }}
            dpr={[1, 2]}
            gl={{ antialias: true, alpha: false }}
            style={{ background: 'linear-gradient(135deg, #0f2410 0%, #1a3d1f 50%, #0f2410 100%)' }}
          >
            <FarmScene />
          </Canvas>
        </Suspense>
      </div>

      <div className="absolute inset-0 z-10 bg-gradient-to-b from-farm-dark/20 via-transparent to-farm-dark/80" />

      <div className="relative z-20 text-center px-6 max-w-4xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.3 }}
        >
          <span className="inline-block bg-farm-green/30 border border-farm-light/30 text-farm-light text-sm font-medium px-4 py-1.5 rounded-full mb-6 tracking-widest uppercase">
            Nairobi, Kenya
          </span>
        </motion.div>

        <motion.h1
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.9, delay: 0.5 }}
          className="font-serif text-5xl md:text-7xl lg:text-8xl font-bold text-farm-cream leading-tight mb-6"
        >
          Mukabwa
          <span className="block text-farm-light italic">Farms</span>
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.7 }}
          className="text-farm-ivory/80 text-xl md:text-2xl max-w-2xl mx-auto mb-10 font-light leading-relaxed"
        >
          From our fields to your family — pure, natural, and grown with care.
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.9 }}
          className="flex flex-col sm:flex-row gap-4 justify-center"
        >
          <a href="#products" className="btn-primary text-base">
            Explore Our Products
          </a>
          <a href="#contact" className="btn-outline text-base">
            Contact Us
          </a>
        </motion.div>
      </div>

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1.5, duration: 1 }}
        className="absolute bottom-10 left-1/2 -translate-x-1/2 z-20 flex flex-col items-center gap-2"
      >
        <span className="text-farm-light/60 text-xs tracking-widest uppercase">Scroll</span>
        <div className="w-px h-12 bg-gradient-to-b from-farm-light/60 to-transparent animate-pulse" />
      </motion.div>
    </section>
  )
}
