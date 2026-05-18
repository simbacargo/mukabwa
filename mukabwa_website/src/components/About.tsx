import { useRef } from 'react'
import { motion, useInView } from 'framer-motion'

const stats = [
  { value: 'Fresh', label: 'Daily harvests straight from the farm' },
  { value: 'Natural', label: 'No artificial additives or preservatives' },
  { value: 'Local', label: 'Proudly grown in Nairobi, Kenya' },
  { value: 'Quality', label: 'Every product meets our strict standards' },
]

const fadeUp = {
  hidden: { opacity: 0, y: 40 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    transition: { delay: i * 0.15, duration: 0.7, ease: 'easeOut' as const },
  }),
}

export default function About() {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-80px' })

  return (
    <section id="about" ref={ref} className="py-28 px-6 relative overflow-hidden">
      <div className="absolute top-0 right-0 w-96 h-96 bg-farm-green/5 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none" />
      <div className="absolute bottom-0 left-0 w-64 h-64 bg-farm-brown/5 rounded-full blur-3xl translate-y-1/2 -translate-x-1/2 pointer-events-none" />

      <div className="max-w-7xl mx-auto">
        <div className="grid lg:grid-cols-2 gap-16 items-center">
          <div>
            <motion.span
              custom={0}
              variants={fadeUp}
              initial="hidden"
              animate={inView ? 'visible' : 'hidden'}
              className="inline-block text-farm-light text-sm font-medium tracking-widest uppercase mb-4"
            >
              Our Story
            </motion.span>

            <motion.h2
              custom={1}
              variants={fadeUp}
              initial="hidden"
              animate={inView ? 'visible' : 'hidden'}
              className="section-heading mb-6"
            >
              Rooted in the Land,
              <span className="block text-farm-light italic">Built on Trust</span>
            </motion.h2>

            <motion.p
              custom={2}
              variants={fadeUp}
              initial="hidden"
              animate={inView ? 'visible' : 'hidden'}
              className="text-farm-ivory/70 text-lg leading-relaxed mb-6"
            >
              Mukabwa Farms was born from a simple belief: that the people of Nairobi deserve
              access to genuinely fresh, naturally raised produce. We started small — a handful
              of animals, a patch of land — and have grown into a full farm operation supplying
              quality dairy, eggs, and vegetables to families across the city.
            </motion.p>

            <motion.p
              custom={3}
              variants={fadeUp}
              initial="hidden"
              animate={inView ? 'visible' : 'hidden'}
              className="text-farm-ivory/70 text-lg leading-relaxed mb-10"
            >
              Every animal on our farm is cared for with respect. Every crop is tended with
              patience. We don't cut corners because the families eating our food deserve better.
            </motion.p>

            <motion.a
              custom={4}
              variants={fadeUp}
              initial="hidden"
              animate={inView ? 'visible' : 'hidden'}
              href="#contact"
              className="btn-primary"
            >
              Get to Know Us
            </motion.a>
          </div>

          <div className="grid grid-cols-2 gap-4">
            {stats.map((s, i) => (
              <motion.div
                key={s.value}
                custom={i + 2}
                variants={fadeUp}
                initial="hidden"
                animate={inView ? 'visible' : 'hidden'}
                className="card p-6 text-center group"
              >
                <div className="font-serif text-3xl font-bold text-farm-light mb-2 group-hover:text-farm-cream transition-colors">
                  {s.value}
                </div>
                <div className="text-farm-ivory/60 text-sm leading-snug">{s.label}</div>
              </motion.div>
            ))}
          </div>
        </div>

        <motion.div
          custom={6}
          variants={fadeUp}
          initial="hidden"
          animate={inView ? 'visible' : 'hidden'}
          className="mt-20 grid grid-cols-1 md:grid-cols-3 gap-6"
        >
          {[
            { icon: '🌿', title: 'Sustainable Practices', desc: 'We farm in harmony with nature, minimising waste and protecting the land for future generations.' },
            { icon: '🐄', title: 'Ethical Animal Care', desc: 'Our livestock roam free, eat natural feed, and live in conditions that prioritise their wellbeing.' },
            { icon: '🤝', title: 'Community First', desc: 'We source locally, employ locally, and give back to the Nairobi community that supports us.' },
          ].map((item, i) => (
            <motion.div
              key={item.title}
              custom={7 + i}
              variants={fadeUp}
              initial="hidden"
              animate={inView ? 'visible' : 'hidden'}
              className="flex gap-4 p-6 bg-farm-deep/40 rounded-2xl border border-farm-green/20 hover:border-farm-light/30 transition-all"
            >
              <span className="text-3xl flex-shrink-0">{item.icon}</span>
              <div>
                <h3 className="font-serif font-semibold text-farm-cream mb-2">{item.title}</h3>
                <p className="text-farm-ivory/60 text-sm leading-relaxed">{item.desc}</p>
              </div>
            </motion.div>
          ))}
        </motion.div>
      </div>
    </section>
  )
}
