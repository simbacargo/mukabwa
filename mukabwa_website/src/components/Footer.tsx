export default function Footer() {
  const year = new Date().getFullYear()

  return (
    <footer className="bg-farm-dark border-t border-farm-green/20 pt-16 pb-8 px-6">
      <div className="max-w-7xl mx-auto">
        <div className="grid md:grid-cols-3 gap-12 mb-12">
          <div>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-full bg-farm-green flex items-center justify-center text-farm-cream font-serif font-bold text-lg">
                M
              </div>
              <span className="font-serif text-xl font-bold text-farm-cream">Mukabwa Farms</span>
            </div>
            <p className="text-farm-ivory/50 text-sm leading-relaxed">
              A family farm in Nairobi, Kenya — raising animals and growing food the right way.
              Quality, honesty, and freshness in every product.
            </p>
          </div>

          <div>
            <h4 className="text-farm-cream font-semibold mb-4 text-sm uppercase tracking-widest">Quick Links</h4>
            <ul className="space-y-2">
              {[
                { label: 'About Us', href: '#about' },
                { label: 'Our Products', href: '#products' },
                { label: 'Why Mukabwa', href: '#why-us' },
                { label: 'Gallery', href: '#gallery' },
                { label: 'Contact', href: '#contact' },
              ].map((link) => (
                <li key={link.href}>
                  <a
                    href={link.href}
                    className="text-farm-ivory/50 hover:text-farm-light text-sm transition-colors"
                  >
                    {link.label}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h4 className="text-farm-cream font-semibold mb-4 text-sm uppercase tracking-widest">Contact Us</h4>
            <ul className="space-y-3">
              <li>
                <a href="tel:+254731842917" className="text-farm-ivory/50 hover:text-farm-light text-sm transition-colors flex items-center gap-2">
                  <span className="text-farm-green">📞</span> 0731 842 917
                </a>
              </li>
              <li>
                <a href="tel:+254731274175" className="text-farm-ivory/50 hover:text-farm-light text-sm transition-colors flex items-center gap-2">
                  <span className="text-farm-green">📞</span> 0731 274 175
                </a>
              </li>
              <li>
                <a href="mailto:mukabwa@gmail.com" className="text-farm-ivory/50 hover:text-farm-light text-sm transition-colors flex items-center gap-2">
                  <span className="text-farm-green">✉️</span> mukabwa@gmail.com
                </a>
              </li>
              <li className="text-farm-ivory/50 text-sm flex items-center gap-2">
                <span className="text-farm-green">📍</span> Nairobi, Kenya
              </li>
            </ul>
          </div>
        </div>

        <div className="border-t border-farm-green/20 pt-8 flex flex-col md:flex-row items-center justify-between gap-4">
          <p className="text-farm-ivory/30 text-xs">
            © {year} Mukabwa Farms. All rights reserved.
          </p>
          <p className="text-farm-ivory/30 text-xs">
            Fresh produce from Nairobi, Kenya
          </p>
        </div>
      </div>
    </footer>
  )
}
