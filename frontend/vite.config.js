import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Forward API and websocket calls to the .NET backend (no CORS setup needed)
export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // lets other devices on your Wi-Fi open the app
    proxy: {
      "/api": "http://localhost:5217",
      "/hub": { target: "http://localhost:5217", ws: true },
    },
  },
});
