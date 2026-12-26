// Regenerate after replacing narration. Only store 40 amplitude samples/sec, never audio.
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const folder = new URL('../public/guide/', import.meta.url);
const {sections} = JSON.parse(readFileSync(new URL('narration.json', folder)));
const samples = {};
for (const {audio} of sections) {
  if (audio.includes('/mode-')) continue;
  const file = fileURLToPath(new URL('../'+audio,folder));
  const pcm = execFileSync('ffmpeg',['-v','error','-i',file,'-ac','1','-ar','8000','-f','s16le','-']);
  const levels = [];
  for (let start=0; start<pcm.length; start+=400) {
    let power=0;
    for(let pos=start;pos<Math.min(start+400,pcm.length);pos+=2) power += pcm.readInt16LE(pos)**2;
    levels.push(Math.sqrt(power/200));
  }
  const reference = [...levels].sort((a,b)=>a-b)[Math.floor(levels.length*.94)] || 1;
  samples[audio] = levels.map(value => Math.round(15*Math.sqrt(Math.min(1,Math.max(0,value/reference-.035)))).toString(16)).join('');
}
writeFileSync(new URL('mouth.json',folder),JSON.stringify(samples)+'\n');
