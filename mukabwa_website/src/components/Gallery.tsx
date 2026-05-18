import { useRef } from 'react'
import { motion, useInView } from 'framer-motion'

const images = [
  {
    label: 'Our Dairy Herd',
    gradient: 'from-farm-deep via-farm-green to-farm-mid',
    icon: '🐄',
    span: 'lg:col-span-2 lg:row-span-2',
    height: 'h-80 lg:h-full',
  },
  {
    label: 'Morning Milk Collection',
    gradient: 'from-farm-soil via-farm-brown to-farm-tan',
    icon: '🥛',
    span: '',
    height: 'h-48',
  },
  {
    label: 'Free-Range Poultry',
    gradient: 'from-farm-mid via-farm-light to-farm-cream/30',
    icon: '🐓',
    span: '',
    height: 'h-48',
  },
  {
    label: 'Vegetable Gardens',
    gradient: 'from-farm-green via-farm-deep to-farm-dark',
    icon: '🥬',
    span: 'lg:col-span-2',
    height: 'h-56',
  },
  {
    label: 'Farm Sunrise',
    gradient: 'from-farm-soil via-farm-tan to-farm-brown',
    icon: '🌅',
    span: '',
    height: 'h-56',
  },
  {
    label: 'Fresh Eggs Daily',
    gradient: 'from-farm-brown via-farm-soil to-farm-dark',
    icon: '🥚',
    span: '',
    height: 'h-56',
  },
]

const fadeIn = {
  hidden: { opacity: 0, scale: 0.95 },
  visible: (i: number) => ({
    opacity: 1,
    scale: 1,
    transition: { delay: i * 0.08, duration: 0.6, ease: 'easeOut' as const },
  }),
}

export default function Gallery() {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-60px' })

  return (
    <section id="gallery" ref={ref} className="py-28 px-6 bg-farm-deep/20">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-16">
          <motion.span
            initial={{ opacity: 0 }}
            animate={inView ? { opacity: 1 } : {}}
            transition={{ duration: 0.6 }}
            className="inline-block text-farm-light text-sm font-medium tracking-widest uppercase mb-4"
          >
            Life on the Farm
          </motion.span>
          <motion.h2
            initial={{ opacity: 0, y: 30 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.1 }}
            className="section-heading mb-4"
          >
            A Glimpse of
            <span className="text-farm-light italic"> Mukabwa</span>
          </motion.h2>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.2 }}
            className="section-sub"
          >
            Every day on our farm is a new chapter — from the first light of dawn to evening chores.
          </motion.p>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 auto-rows-auto">
          {images.map((img, i) => (
            <motion.div
              key={img.label}
              custom={i}
              variants={fadeIn}
              initial="hidden"
              animate={inView ? 'visible' : 'hidden'}
              className={`${img.span} ${img.height} rounded-2xl overflow-hidden relative group cursor-pointer`}
            >
              <div
                className={`absolute inset-0 bg-gradient-to-br ${img.gradient} opacity-80 group-hover:opacity-90 transition-opacity duration-500`}
              />
              <div className="absolute inset-0 bg-farm-dark/20 group-hover:bg-farm-dark/10 transition-colors duration-500" />

              <div className="absolute inset-0 flex flex-col items-center justify-center p-4">
                <span className="text-5xl mb-3 group-hover:scale-125 transition-transform duration-500 drop-shadow-lg">
                  {img.icon}
                </span>
                <span className="text-farm-cream/90 text-sm font-medium text-center tracking-wide drop-shadow">
                  {img.label}
                </span>
              </div>

              <div className="absolute inset-0 border-2 border-transparent group-hover:border-farm-light/30 rounded-2xl transition-all duration-500" />
            </motion.div>
          ))}
        </div>

        <motion.p
          initial={{ opacity: 0 }}
          animate={inView ? { opacity: 1 } : {}}
          transition={{ duration: 0.7, delay: 0.8 }}
          className="text-center text-farm-ivory/40 text-sm mt-8"
        >
          Photos coming soon — we're busy farming! Follow us for behind-the-scenes updates.
        </motion.p>
      </div>
    </section>
  )
}
