/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        priority: {
          critical: '#EF4444',
          high: '#F97316', 
          medium: '#EAB308',
          low: '#22C55E'
        },
        status: {
          open: '#DC2626',
          'in-progress': '#F97316',
          resolved: '#3B82F6',
          closed: '#059669'
        }
      }
    },
  },
  plugins: [],
}