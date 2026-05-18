import { useRef } from 'react'
import { motion, useInView } from 'framer-motion'

const testimonials = [
  {
    name: 'Grace Wambui',
    role: 'Restaurant Owner, Westlands',
    initials: 'GW',
    color: 'from-farm-green to-farm-mid',
    quote:
      "We switched our restaurant to Mukabwa dairy and eggs six months ago and the difference is remarkable. Our customers have noticed — they ask what changed, and we're proud to tell them. The consistency and freshness is unlike anything we had from our previous supplier.",
    stars: 5,
  },
  {
    name: 'James Omondi',
    role: 'Family Customer, Karen',
    initials: 'JO',
    color: 'from-farm-brown to-farm-tan',
    quote:
      "My children refuse to eat supermarket eggs now. Once they tasted Mukabwa's free-range eggs, that was it. The yolks are so rich and yellow — you can tell immediately these birds are well cared for. We order weekly and they've never let us down.",
    stars: 5,
  },
]

function Stars({ count }: { count: number }) {
  return (
    <div className="flex gap-1">
      {Array.from({ length: count }).map((_, i) => (
        <svg key={i} className="w-4 h-4 text-farm-tan fill-current" viewBox="0 0 20 20">
          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
        </svg>
      ))}
    </div>
  )
}

export default function Testimonials() {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-60px' })

  return (
    <section ref={ref} className="py-28 px-6 relative">
      <div className="absolute inset-0 pointer-events-none overflow-hidden">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full h-px bg-gradient-to-r from-transparent via-farm-green/30 to-transparent" />
        <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-full h-px bg-gradient-to-r from-transparent via-farm-green/30 to-transparent" />
      </div>

      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-16">
          <motion.span
            initial={{ opacity: 0 }}
            animate={inView ? { opacity: 1 } : {}}
            transition={{ duration: 0.6 }}
            className="inline-block text-farm-light text-sm font-medium tracking-widest uppercase mb-4"
          >
            What Our Customers Say
          </motion.span>
          <motion.h2
            initial={{ opacity: 0, y: 30 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.1 }}
            className="section-heading mb-4"
          >
            Trusted by
            <span className="text-farm-light italic"> Nairobi Families</span>
          </motion.h2>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.2 }}
            className="section-sub"
          >
            The best proof of our quality is the people who come back week after week.
          </motion.p>
        </div>

        <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          {testimonials.map((t, i) => (
            <motion.div
              key={t.name}
              initial={{ opacity: 0, y: 40 }}
              animate={inView ? { opacity: 1, y: 0 } : {}}
              transition={{ delay: 0.3 + i * 0.15, duration: 0.7 }}
              className="card p-8 flex flex-col gap-6"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className={`w-12 h-12 rounded-full bg-gradient-to-br ${t.color} flex items-center justify-center text-farm-cream font-serif font-bold text-lg flex-shrink-0`}>
                    {t.initials}
                  </div>
                  <div>
                    <div className="text-farm-cream font-semibold">{t.name}</div>
                    <div className="text-farm-ivory/50 text-sm">{t.role}</div>
                  </div>
                </div>
                <Stars count={t.stars} />
              </div>

              <blockquote className="text-farm-ivory/70 text-sm leading-relaxed italic border-l-2 border-farm-light/30 pl-4">
                "{t.quote}"
              </blockquote>
            </motion.div>
          ))}
        </div>

        <motion.p
          initial={{ opacity: 0 }}
          animate={inView ? { opacity: 1 } : {}}
          transition={{ duration: 0.7, delay: 0.7 }}
          className="text-center text-farm-ivory/40 text-sm mt-10"
        >
          We're just getting started — more stories coming as our community grows.
        </motion.p>
      </div>
    </section>
  )
}
