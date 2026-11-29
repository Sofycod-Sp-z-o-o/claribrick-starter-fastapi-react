/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// The tokens live at the repository root (../styles/tokens.css): the platform replaces that file with the project's tokens.
export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
    fs: { allow: [".."] },
    proxy: { "/api": process.env.VITE_API_PROXY ?? "http://localhost:8080" },
  },
  build: { outDir: "dist", sourcemap: false },
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    css: false,
  },
});
