import { defineConfig } from "@playwright/test";
export default defineConfig({
 testMatch:"**/*.spec.js", workers:1,
 use:{baseURL:"http://127.0.0.1:4173",launchOptions:{executablePath:process.env.CHROME_PATH}},
 webServer:{
 command:"python -m uvicorn backend.main:app --host 127.0.0.1 --port 4173",
 cwd:"..",env:{SERVE_FRONTEND:"1"},url:"http://127.0.0.1:4173/api/health",reuseExistingServer:false}
})
