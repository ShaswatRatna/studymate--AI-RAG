/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        ink: {
          950: '#0B0D14',
          900: '#12141F',
          800: '#1A1D2B',
          700: '#252938',
          600: '#363B4E',
        },
        highlight: {
          400: '#F2C572',
          500: '#E8A33D',
          600: '#C9812A',
        },
        paper: {
          50: '#FBF9F4',
          100: '#F5F1E8',
          200: '#EAE3D3',
        },
      },
      fontFamily: {
        display: ['"Source Serif 4"', 'Georgia', 'ui-serif', 'serif'],
        sans: ['"Inter"', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
