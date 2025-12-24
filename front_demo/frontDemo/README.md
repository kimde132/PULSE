# setup
```bash
npm i axios
npm i -D tailwindcss @tailwindcss/vite
```
## vite.config.js
```javascript
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [
    tailwindcss(),
  ],
```