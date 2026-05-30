/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Custom dark theme palette with blue accents
        dark: {
          50:  '#e8eaed',
          100: '#bfc4cc',
          200: '#959dab',
          300: '#6b778a',
          400: '#4c5b72',
          500: '#2d3f5a',
          600: '#263552',
          700: '#1e2b48',
          800: '#16213e',
          900: '#0d1530',
          950: '#080d1f',
        },
        accent: {
          50:  '#e3f0ff',
          100: '#b8d8ff',
          200: '#8abfff',
          300: '#5ca6ff',
          400: '#3893ff',
          500: '#1480ff',
          600: '#0070f3',
          700: '#005dd4',
          800: '#004ab5',
          900: '#002e85',
        },
        neon: {
          blue:   '#00d4ff',
          purple: '#a855f7',
          green:  '#10b981',
          amber:  '#f59e0b',
          rose:   '#f43f5e',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        display: ['Inter', 'system-ui', 'sans-serif'],
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
        'grid-pattern': 'linear-gradient(to right, rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,255,0.03) 1px, transparent 1px)',
      },
      backgroundSize: {
        'grid': '24px 24px',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'shimmer': 'shimmer 2s linear infinite',
        'float': 'float 6s ease-in-out infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
      },
      keyframes: {
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-10px)' },
        },
        glow: {
          '0%': { boxShadow: '0 0 5px rgba(20, 128, 255, 0.2), 0 0 20px rgba(20, 128, 255, 0.1)' },
          '100%': { boxShadow: '0 0 10px rgba(20, 128, 255, 0.4), 0 0 40px rgba(20, 128, 255, 0.2)' },
        },
      },
      boxShadow: {
        'glow-blue': '0 0 15px rgba(20, 128, 255, 0.3), 0 0 45px rgba(20, 128, 255, 0.1)',
        'glow-purple': '0 0 15px rgba(168, 85, 247, 0.3), 0 0 45px rgba(168, 85, 247, 0.1)',
        'card': '0 4px 6px -1px rgba(0, 0, 0, 0.3), 0 2px 4px -2px rgba(0, 0, 0, 0.2)',
        'card-hover': '0 10px 25px -5px rgba(0, 0, 0, 0.4), 0 8px 10px -6px rgba(0, 0, 0, 0.3)',
      },
    },
  },
  plugins: [],
}
