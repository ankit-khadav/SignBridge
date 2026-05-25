/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#070d1c",
        panel: "#0c1426",
        edge: "#1b2640",
      },
    },
  },
  plugins: [],
};