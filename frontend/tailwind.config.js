/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        bg: '#111111',
        bg2: '#191919',
        card: '#202020',
        card2: '#2A2A2A',
        accent: '#FF7A18',
        accent2: '#FF9A3D',
        ink: '#F5F5F5',
        muted: '#A1A1AA',
        line: '#333333',
        ok: '#4ADE80',
        bad: '#F87171',
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'system-ui', 'sans-serif'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
