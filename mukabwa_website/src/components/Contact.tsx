import { useRef, useState } from 'react'
import { motion, useInView } from 'framer-motion'

const contactInfo = [
  {
    icon: (
      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 6.75c0 8.284 6.716 15 15 15h2.25a2.25 2.25 0 002.25-2.25v-1.372c0-.516-.351-.966-.852-1.091l-4.423-1.106c-.44-.11-.902.055-1.173.417l-.97 1.293c-.282.376-.769.542-1.21.38a12.035 12.035 0 01-7.143-7.143c-.162-.441.004-.928.38-1.21l1.293-.97c.363-.271.527-.734.417-1.173L6.963 3.102a1.125 1.125 0 00-1.091-.852H4.5A2.25 2.25 0 002.25 4.5v2.25z" />
      </svg>
    ),
    label: 'Phone',
    lines: ['0731 842 917', '0731 274 175'],
    href: 'tel:+254731842917',
  },
  {
    icon: (
      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25m19.5 0v.243a2.25 2.25 0 01-1.07 1.916l-7.5 4.615a2.25 2.25 0 01-2.36 0L3.32 8.91a2.25 2.25 0 01-1.07-1.916V6.75" />
      </svg>
    ),
    label: 'Email',
    lines: ['mukabwa@gmail.com'],
    href: 'mailto:mukabwa@gmail.com',
  },
  {
    icon: (
      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M15 10.5a3 3 0 11-6 0 3 3 0 016 0z" />
        <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1115 0z" />
      </svg>
    ),
    label: 'Location',
    lines: ['Nairobi, Kenya'],
    href: null,
  },
]

export default function Contact() {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-60px' })
  const [submitted, setSubmitted] = useState(false)
  const [form, setForm] = useState({ name: '', phone: '', message: '' })

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    const body = encodeURIComponent(`Name: ${form.name}\nPhone: ${form.phone}\nMessage: ${form.message}`)
    window.location.href = `mailto:mukabwa@gmail.com?subject=${encodeURIComponent('Enquiry from Mukabwa Farms Website')}&body=${body}`
    setSubmitted(true)
  }

  return (
    <section id="contact" ref={ref} className="py-28 px-6 bg-farm-deep/20 relative overflow-hidden">
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute bottom-0 left-0 right-0 h-64 bg-gradient-to-t from-farm-dark to-transparent" />
      </div>

      <div className="max-w-7xl mx-auto relative">
        <div className="text-center mb-16">
          <motion.span
            initial={{ opacity: 0 }}
            animate={inView ? { opacity: 1 } : {}}
            transition={{ duration: 0.6 }}
            className="inline-block text-farm-light text-sm font-medium tracking-widest uppercase mb-4"
          >
            Reach Out
          </motion.span>
          <motion.h2
            initial={{ opacity: 0, y: 30 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.1 }}
            className="section-heading mb-4"
          >
            Let's Start a
            <span className="text-farm-light italic"> Conversation</span>
          </motion.h2>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={inView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.2 }}
            className="section-sub"
          >
            Whether you're a home cook, restaurateur, or retailer — we'd love to hear from you.
          </motion.p>
        </div>

        <div className="grid lg:grid-cols-2 gap-12 items-start">
          <motion.div
            initial={{ opacity: 0, x: -40 }}
            animate={inView ? { opacity: 1, x: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.3 }}
          >
            <h3 className="font-serif text-2xl font-semibold text-farm-cream mb-8">
              Get in Touch
            </h3>

            <div className="space-y-6 mb-10">
              {contactInfo.map((item) => (
                <div key={item.label} className="flex items-start gap-4">
                  <div className="w-10 h-10 rounded-xl bg-farm-green/20 border border-farm-green/30 flex items-center justify-center text-farm-light flex-shrink-0 mt-0.5">
                    {item.icon}
                  </div>
                  <div>
                    <div className="text-farm-ivory/50 text-xs uppercase tracking-widest mb-1">{item.label}</div>
                    {item.lines.map((line) =>
                      item.href ? (
                        <a key={line} href={item.href} className="block text-farm-cream font-medium hover:text-farm-light transition-colors">
                          {line}
                        </a>
                      ) : (
                        <span key={line} className="block text-farm-cream font-medium">{line}</span>
                      )
                    )}
                  </div>
                </div>
              ))}
            </div>

            <div className="p-6 bg-farm-deep/60 rounded-2xl border border-farm-green/20">
              <p className="text-farm-ivory/70 text-sm leading-relaxed">
                <span className="text-farm-light font-medium">Farm visits welcome.</span>{' '}
                Call ahead to arrange a visit — we're happy to show you around, meet the animals,
                and talk about what works for your needs.
              </p>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: 40 }}
            animate={inView ? { opacity: 1, x: 0 } : {}}
            transition={{ duration: 0.7, delay: 0.4 }}
          >
            {submitted ? (
              <div className="card p-10 text-center flex flex-col items-center gap-4">
                <span className="text-5xl">✅</span>
                <h3 className="font-serif text-xl text-farm-cream font-semibold">Message Prepared!</h3>
                <p className="text-farm-ivory/60 text-sm">Your email client should have opened. If not, email us directly at mukabwa@gmail.com</p>
                <button onClick={() => setSubmitted(false)} className="btn-outline text-sm py-2 px-6 mt-2">
                  Send Another
                </button>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="card p-8 space-y-5">
                <h3 className="font-serif text-xl font-semibold text-farm-cream">Send an Enquiry</h3>

                <div>
                  <label className="block text-farm-ivory/60 text-xs uppercase tracking-widest mb-2">
                    Your Name
                  </label>
                  <input
                    type="text"
                    required
                    value={form.name}
                    onChange={(e) => setForm({ ...form, name: e.target.value })}
                    placeholder="e.g. Grace Wambui"
                    className="w-full bg-farm-dark/60 border border-farm-green/30 rounded-xl px-4 py-3 text-farm-ivory placeholder-farm-ivory/30 focus:outline-none focus:border-farm-light/50 transition-colors text-sm"
                  />
                </div>

                <div>
                  <label className="block text-farm-ivory/60 text-xs uppercase tracking-widest mb-2">
                    Phone Number
                  </label>
                  <input
                    type="tel"
                    value={form.phone}
                    onChange={(e) => setForm({ ...form, phone: e.target.value })}
                    placeholder="e.g. 0712 345 678"
                    className="w-full bg-farm-dark/60 border border-farm-green/30 rounded-xl px-4 py-3 text-farm-ivory placeholder-farm-ivory/30 focus:outline-none focus:border-farm-light/50 transition-colors text-sm"
                  />
                </div>

                <div>
                  <label className="block text-farm-ivory/60 text-xs uppercase tracking-widest mb-2">
                    Message
                  </label>
                  <textarea
                    required
                    rows={4}
                    value={form.message}
                    onChange={(e) => setForm({ ...form, message: e.target.value })}
                    placeholder="Tell us what you're looking for — dairy, eggs, vegetables, livestock..."
                    className="w-full bg-farm-dark/60 border border-farm-green/30 rounded-xl px-4 py-3 text-farm-ivory placeholder-farm-ivory/30 focus:outline-none focus:border-farm-light/50 transition-colors text-sm resize-none"
                  />
                </div>

                <button type="submit" className="btn-primary w-full text-center">
                  Send Enquiry
                </button>
              </form>
            )}
          </motion.div>
        </div>
      </div>
    </section>
  )
}
