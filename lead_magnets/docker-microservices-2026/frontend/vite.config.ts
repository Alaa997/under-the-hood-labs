import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "0.0.0.0",
    port: 5173,
    watch: {
      usePolling: true,
    },
    // Fallback proxy when running `npm run dev` outside Nginx Gateway
    proxy: {
      "/api/products": {
        target: "http://product-api:5001",
        changeOrigin: true,
      },
      "/api/users": {
        target: "http://user-api:5002",
        changeOrigin: true,
      },
      "/api/ai": {
        target: "http://ai-recommender:8000",
        changeOrigin: true,
      },
    },
  },
});
