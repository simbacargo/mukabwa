import { useRef } from 'react'
import { motion, useInView } from 'framer-motion'

const products = [
  {
    id: 'dairy',
    emoji: '🥛',
    gradient: 'from-farm-deep to-farm-green',
    accent: 'bg-farm-light/20',
    title: 'Fresh Dairy',
    subtitle: 'Daily from our herd',
    description:
      'Whole milk, cream, and cultured products from our grass-fed cows. Collected fresh every morning and delivered the same day — no cold-chain shortcuts.',
    highlights: ['Whole milk', 'Cultured yoghurt', 'Fresh cream'],
  },
  {
    id: 'eggs',
    emoji: '🥚',
    gradient: 'from-farm-soil to-farm-brown',
    accent: 'bg-farm-tan/20',
    title: 'Free-Range Eggs',
    subtitle: 'Happy hens, great eggs',
    description:
      'Our hens roam open pasture and eat a natural diet. The result: eggs with deep golden yolks, rich flavour, and nutritional density you can actually taste.',
    highlights: ['Broiler eggs', 'Layer hen eggs', 'Fertile hatching eggs'],
  },
  {
    id: 'livestock',
    emoji: '🐄',
    gradient: 'from-farm-deep to-farm-mid',
    accent: 'bg-farm-mid/20',
    title: 'Livestock',
    subtitle: 'Quality breeds',
    description:
      'We raise and sell quality cattle, goats, and poultry for breeding and commercial purposes. All animals are vaccinated, health-certified, and well-documented.',
    highlights: ['Dairy cattle', 'Goats', 'Broiler & layer poultry'],
  },
  {
    id: 'vegetables',
    emoji: '🥬',
    gradient: 'from-farm-green to-farm-mid',
    accent: 'bg-farm-light/20',
    title: 'Farm Vegetables',
    subtitle: 'Grown in rich soil',
    description:
      'Seasonal vegetables grown without synthetic pesticides. Harvested at peak ripeness and available for direct purchase at the farm or through our delivery network.',
    highlights: ['Leafy greens', 'Root vegetables', 'Seasonal produce'],
  },
]

const fadeUp = {
  hidden: { opacity: 0, y: 50 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    transition: { delay: i * 0.12, duration: 0.7, ease: 'easeOut' as const },
  }),
}

export default function Products() {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-60px' })

  return (
    <section id="products" ref={ref} className="py-28 px-6 bg-farm-deep/30 relative">
      <div className="absolute inset-0 bg-gradient-to-b from-transparent via-farm-soil/10 to-transparent pointer-events-none" />

      <div className="max-w-7xl mx-auto relative">
        <div className="text-center mb-16">
          <motion.span
            initial={{ opacity: 0 }}
            animate={inView ? { opacity: 1 } : {}}
            transition={{ duration: 0.6 }}
            className="inline-block text-farm-light text-sm font-medium tracking-widest uppercase mb-4"
          >
            What We Produce
          </motion.span>
          <motion.h2
            initial={{ opacity: 0, y: 30 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.1 }}
            className="section-heading mb-4"
          >
            Pure Products,
            <span className="text-farm-light italic"> Honest Farming</span>
          </motion.h2>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.2 }}
            className="section-sub"
          >
            Everything on our farm is raised and grown with the same care we'd want for our own families.
          </motion.p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {products.map((p, i) => (
            <motion.div
              key={p.id}
              custom={i}
              variants={fadeUp}
              initial="hidden"
              animate={inView ? 'visible' : 'hidden'}
              className="card flex flex-col group"
            >
              <div className={`bg-gradient-to-br ${p.gradient} p-8 flex items-center justify-center`}>
                <span className="text-6xl drop-shadow-lg group-hover:scale-110 transition-transform duration-300 block">
                  {p.emoji}
                </span>
              </div>

              <div className="p-6 flex flex-col flex-1">
                <span className="text-farm-light text-xs font-medium tracking-widest uppercase mb-1">
                  {p.subtitle}
                </span>
                <h3 className="font-serif text-xl font-bold text-farm-cream mb-3">
                  {p.title}
                </h3>
                <p className="text-farm-ivory/60 text-sm leading-relaxed mb-4 flex-1">
                  {p.description}
                </p>
                <ul className="space-y-1.5 mb-6">
                  {p.highlights.map((h) => (
                    <li key={h} className="flex items-center gap-2 text-sm text-farm-ivory/70">
                      <span className="w-1.5 h-1.5 rounded-full bg-farm-light flex-shrink-0" />
                      {h}
                    </li>
                  ))}
                </ul>
                <a
                  href="#contact"
                  className="text-center btn-outline text-sm py-2 px-4 border-farm-green/50 text-farm-light hover:bg-farm-green/20 hover:text-farm-cream"
                >
                  Enquire for Pricing
                </a>
              </div>
            </motion.div>
          ))}
        </div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.7, delay: 0.6 }}
          className="mt-12 text-center p-8 bg-farm-deep/60 rounded-3xl border border-farm-green/20"
        >
          <p className="text-farm-ivory/70 text-lg mb-4">
            Interested in bulk orders or regular supply agreements?
          </p>
          <a href="#contact" className="btn-primary">
            Talk to Us
          </a>
        </motion.div>
      </div>
    </section>
  )
}
