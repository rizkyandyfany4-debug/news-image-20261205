import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Entry point: copy entry.png into the grader's output directory.
// The output directory is created when missing and is never deleted.
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

if (!existsSync(src)) {
  fail("entry.png not found next to main.ts");
}

const buf = readFileSync(src);

// PNG signature: 89 50 4E 47 0D 0A 1A 0A
const signature = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
for (let i = 0; i < signature.length; i++) {
  if (buf[i] !== signature[i]) {
    fail("entry.png is not a PNG file");
  }
}
if (buf.length > 1024 * 1024) {
  fail(`entry.png is ${buf.length} bytes, larger than the 1 MiB limit`);
}

// IHDR chunk: width at offset 16, height at offset 20 (big-endian).
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  fail(`entry.png is ${width}x${height}, larger than the 1024x1024 limit`);
}

mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "entry.png");
copyFileSync(src, dest);
console.log(`wrote ${dest} (${width}x${height}, ${buf.length} bytes)`);
