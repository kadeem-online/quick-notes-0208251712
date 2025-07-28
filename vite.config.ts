import { defineConfig, UserConfig } from "vite";
import path from "path";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig(({ command, mode }): UserConfig => {
	const config: UserConfig = {
		build: {
			manifest: true,
			outDir: path.resolve(__dirname, "app/static/dist"),
			rollupOptions: {
				input: {
					// Main entry point for the application
					main: path.resolve(__dirname, "src/main.ts"),
					style: path.resolve(__dirname, "src/style.css"),
				},
			},
		},
		plugins: [
			// Tailwind CSS plugin
			tailwindcss(),
		],
	};

	return config;
});
