/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        jarvis: {
          blue: '#00D9FF',
          dark: '#0A0E27',
          darker: '#050814',
        }
      }
    },
  },
  plugins: [],
}
