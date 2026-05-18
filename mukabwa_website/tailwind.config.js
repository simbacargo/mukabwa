/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        farm: {
          dark:   '#0f2410',
          deep:   '#1a3d1f',
          green:  '#2d6a4f',
          mid:    '#40916c',
          light:  '#74c69d',
          brown:  '#92400e',
          tan:    '#b45309',
          cream:  '#fef9c3',
          ivory:  '#f0fdf4',
          soil:   '#3d1f08',
        },
      },
      fontFamily: {
        serif: ['Playfair Display', 'Georgia', 'serif'],
        sans:  ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
