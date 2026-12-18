import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { resolve, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import assert from "node:assert/strict";

const root = fileURLToPath(new URL("../", import.meta.url));
const { values: { sheets, check } } = parseArgs({ options: { sheets: { type: "string" }, check: { type: "boolean" } } });
const read = f => readFileSync(join(root, f), "utf8");
const people = new Map(read("v2/birth_truth.jsonl").trim().split("\n").map(JSON.parse).map(r => [r.memberId, r.trueAge]));
const prompts = JSON.parse(read("tools/prompts.json"));
const manifest = "art/index.json";
const all = [];
const hash = data => createHash("sha256").update(data).digest("hex");
const magick = args => execFileSync("magick", args, { maxBuffer: 48 * 1024 ** 2 });

function split(source, spec, files) {
  const n = spec.side;
  const [w,h] = magick(["identify","-format","%w %h",source]).toString().split(" ").map(Number);
  assert(w >= 1024 && h >= 1024 && w <= 3000 && h <= 3000 && Math.abs(w/h - 1) < .02);
  const rgb = magick([source,"-depth","8","rgb:-"]);
  function boundaries(axis, length) {
    const change = new Float64Array(length);
    const delta = axis === "x" ? 3 : 3*w;
    for (let y = 1; y < h; y++) for (let x = 1; x < w; x++) {
      const pos = 3*(w*y+x);
      for (let c=0; c<3; c++) change[axis==="x" ? x : y] += Math.abs(rgb[pos+c]-rgb[pos+c-delta]);
    }
    const edges = [0];
    for (let i = 1; i < n; i++) {
      const ideal = Math.round(i * length / n), radius = Math.round(.055 * length / n);
      let best = ideal;
      for (let j = ideal-radius; j<=ideal+radius; j++) if (change[j]>change[best]) best=j;
      edges.push(best);
    }
    return [...edges,length];
  }
  const x = boundaries("x",w), y = boundaries("y",h);
  const args = [source];
  for (const [i,path] of files.entries()) {
    const col=i%n, row=Math.floor(i/n), left=x[col], top=y[row];
    const width=x[col+1]-left, height=y[row+1]-top;
    const size = Math.min(width,height)-Math.ceil(Math.min(width,height)*.045);
    const crop = size+"x"+size+"+"+Math.floor(left+(width-size)/2)+"+"+Math.floor(top+(height-size)/2);
    args.push("(", "+clone", "-crop", crop, "+repage", "-filter", "Lanczos", "-resize", "512x512", "-colorspace", "sRGB", "-strip", "-quality","89","-write",join(root,path),"+delete",")");
  }
  magick([...args,"null:"]);
}

const ids=new Set(), digests=new Set();
for (const spec of prompts) {
  const files = spec.ids.map(id => {
    assert(/^(ny|sf)-\d{4}$/.test(id) && people.has(id) && !ids.has(id));
    ids.add(id);
    const adult = people.get(id)>=18;
    assert.equal(spec.type, adult ? "portrait" : "illustration");
    return "art/"+(adult ? "portraits" : "illustrations")+"/"+id+".jpg";
  });
  if (sheets) {
    const source = resolve(sheets,String(spec.sheet),"original.png");
    if (!existsSync(source)) continue;
    mkdirSync(join(root,"art/portraits"),{recursive:true});
    mkdirSync(join(root,"art/illustrations"),{recursive:true});
    if (files.some(file=>!existsSync(join(root,file)))) split(source,spec,files);
  }
  const meta = magick(["identify","-format","%m %w %h\n",...files.map(p=>join(root,p))]).toString().trim().split("\n");
  files.forEach((file,i)=>{
    assert.equal(meta[i].trim(),"JPEG 512 512",file);
    const bytes=readFileSync(join(root,file));
    const sha256=hash(bytes);
    assert(!digests.has(sha256));
    for (const marker of ["Exif\0", "ICC_PROFILE", "http://ns.adobe.com"]) assert(!bytes.includes(marker));
    digests.add(sha256);
    all.push({memberId:spec.ids[i],file,kind:spec.type,sheet:spec.sheet,tile:i,sha256,bytes:bytes.length});
  });
}
assert.equal(ids.size,people.size);
if(all.length===people.size){
  const result={synthetic:true,usage:"offline character art only",width:512,height:512,items:all};
  if(check) assert.deepEqual(result,JSON.parse(read(manifest)));
  else writeFileSync(join(root,manifest),JSON.stringify(result,null,2)+"\n");
} else process.exitCode=1;
process.stdout.write(JSON.stringify({verified:all.length,total:people.size,unique:digests.size})+"\n");
