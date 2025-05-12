import fs from 'fs';
import path from 'path';

const requiredDirectories = [
    'src/assets/images',
    'src/assets/fonts',
    'src/assets/icons'
];

export function initDirectories() {
    requiredDirectories.forEach(dir => {
        const fullPath = path.resolve(process.cwd(), dir);
        if (!fs.existsSync(fullPath)) {
            fs.mkdirSync(fullPath, { recursive: true });
            console.log(`Created directory: ${dir}`);
        }
    });
} 