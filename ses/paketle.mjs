// ses/ içindeki kayıtları tek dosyada toplar: node ses/paketle.mjs -> public/assets/sfx/sesler.json
import fs from 'fs';import path from 'path';import { fileURLToPath } from 'url';
const D = path.dirname(fileURLToPath(import.meta.url)), o = {};
for (const f of fs.readdirSync(D).sort()) if (/\.(wav|mp3)$/.test(f)) o[f.replace(/\.\w+$/, '')] = fs.readFileSync(path.join(D, f)).toString('base64');
fs.writeFileSync(path.join(D, '../public/assets/sfx/sesler.json'), JSON.stringify(o)); console.log(Object.keys(o).length, 'ses');
