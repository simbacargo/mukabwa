import { useRef } from 'react'
import { motion, useInView } from 'framer-motion'

const reasons = [
  {
    number: '01',
    title: 'Same-Day Freshness',
    description:
      'We harvest and collect daily. Milk is bottled within hours of milking. Eggs are packed the morning they are laid. There are no warehouses in our supply chain.',
    color: 'text-farm-light',
    border: 'border-farm-light/30',
  },
  {
    number: '02',
    title: 'No Hidden Inputs',
    description:
      "We don't use growth hormones, unnecessary antibiotics, or artificial feed supplements. You know exactly what you're getting because we have nothing to hide.",
    color: 'text-farm-tan',
    border: 'border-farm-tan/30',
  },
  {
    number: '03',
    title: 'Traceability',
    description:
      'Every product can be traced back to the specific animal or plot it came from. We keep detailed records because accountability matters to us.',
    color: 'text-farm-mid',
    border: 'border-farm-mid/30',
  },
  {
    number: '04',
    title: 'Direct from Farm',
    description:
      'Buy direct. No middlemen inflating prices or breaking the cold chain. You deal with the people who actually raised the food.',
    color: 'text-farm-light',
    border: 'border-farm-light/30',
  },
  {
    number: '05',
    title: 'Consistent Supply',
    description:
      'Our farm is designed for year-round production. We manage our herd and crops to provide a reliable supply you can count on week after week.',
    color: 'text-farm-tan',
    border: 'border-farm-tan/30',
  },
  {
    number: '06',
    title: 'Personal Relationships',
    description:
      "We're a family farm. When you call us, you speak to someone who knows the animals and the crops personally — not a call centre.",
    color: 'text-farm-mid',
    border: 'border-farm-mid/30',
  },
]

const fadeUp = {
  hidden: { opacity: 0, y: 40 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    transition: { delay: i * 0.1, duration: 0.6, ease: 'easeOut' as const },
  }),
}

export default function WhyUs() {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-60px' })

  return (
    <section id="why-us" ref={ref} className="py-28 px-6 relative overflow-hidden">
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-1/4 -left-32 w-96 h-96 bg-farm-green/8 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 -right-32 w-96 h-96 bg-farm-brown/8 rounded-full blur-3xl" />
      </div>

      <div className="max-w-7xl mx-auto relative">
        <div className="text-center mb-16">
          <motion.span
            initial={{ opacity: 0 }}
            animate={inView ? { opacity: 1 } : {}}
            transition={{ duration: 0.6 }}
            className="inline-block text-farm-light text-sm font-medium tracking-widest uppercase mb-4"
          >
            Why Choose Us
          </motion.span>
          <motion.h2
            initial={{ opacity: 0, y: 30 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.1 }}
            className="section-heading mb-4"
          >
            The Mukabwa
            <span className="text-farm-light italic"> Difference</span>
          </motion.h2>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.2 }}
            className="section-sub"
          >
            In a market full of shortcuts, we choose the harder path — because quality
            cannot be faked, and trust takes years to earn.
          </motion.p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {reasons.map((r, i) => (
            <motion.div
              key={r.number}
              custom={i}
              variants={fadeUp}
              initial="hidden"
              animate={inView ? 'visible' : 'hidden'}
              className={`p-8 rounded-2xl border ${r.border} bg-farm-deep/30 hover:bg-farm-deep/60 transition-all duration-300 group`}
            >
              <div className={`font-serif text-4xl font-bold ${r.color} opacity-40 mb-4 group-hover:opacity-70 transition-opacity`}>
                {r.number}
              </div>
              <h3 className="font-serif text-xl font-semibold text-farm-cream mb-3">
                {r.title}
              </h3>
              <p className="text-farm-ivory/60 text-sm leading-relaxed">
                {r.description}
              </p>
            </motion.div>
          ))}
        </div>

        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={inView ? { opacity: 1, scale: 1 } : {}}
          transition={{ duration: 0.7, delay: 0.7 }}
          className="mt-16 grid md:grid-cols-3 gap-1 overflow-hidden rounded-3xl border border-farm-green/20"
        >
          {[
            { metric: '100%', label: 'Natural Feed', sub: 'No artificial supplements' },
            { metric: 'Daily', label: 'Fresh Harvest', sub: 'Every single morning' },
            { metric: 'Direct', label: 'Farm to You', sub: 'No middlemen involved' },
          ].map((item, i) => (
            <div
              key={item.metric}
              className={`p-10 text-center bg-farm-deep/60 ${i < 2 ? 'md:border-r border-farm-green/20' : ''}`}
            >
              <div className="font-serif text-4xl font-bold text-farm-light mb-2">{item.metric}</div>
              <div className="text-farm-cream font-semibold mb-1">{item.label}</div>
              <div className="text-farm-ivory/50 text-sm">{item.sub}</div>
            </div>
          ))}
        </motion.div>
      </div>
    </section>
  )
}
