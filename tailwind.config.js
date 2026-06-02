/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        apple: {
          blue:    '#0071e3',
          blueDark:'#0058b0',
          gray:    '#f5f5f7',
          text:    '#1d1d1f',
          muted:   '#6e6e73',
          border:  '#d2d2d7',
        },
      },
      fontFamily: {
        sans: ['-apple-system', 'BlinkMacSystemFont', '"SF Pro Display"', 'Inter', 'sans-serif'],
      },
      borderRadius: {
        '2xl': '1rem',
        '3xl': '1.5rem',
      },
      boxShadow: {
        card: '0 2px 20px rgba(0,0,0,0.08)',
        cardHover: '0 8px 40px rgba(0,0,0,0.14)',
      },
    },
  },
  plugins: [],
}
