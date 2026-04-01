/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        bg:      '#0f1117',
        surface: '#1a1d27',
        panel:   '#1e2130',
        border:  '#2a2d3e',
        accent:  '#3b82f6',
        cyan:    '#06b6d4',
        emerald: '#10b981',
        amber:   '#f59e0b',
        rose:    '#f43f5e',
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
    },
  },
  plugins: [],
}
