#!/usr/bin/env node
/**
 * Validates 100% of math expressions extracted by sync-lixue.py against
 * the installed KaTeX engine in weathour.github.io/node_modules/katex.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import katex from "katex";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const mathFile = path.resolve(__dirname, "../src/data/lixue/math-audit.json");
const items = JSON.parse(fs.readFileSync(mathFile, "utf-8"));

const failures = [];
for (const item of items) {
	try {
		katex.renderToString(item.expr, {
			displayMode: Boolean(item.display),
			throwOnError: true,
			strict: false,
		});
	} catch (err) {
		failures.push({
			ctx: item.ctx,
			display: item.display,
			expr: item.expr,
			error: String(err?.message || err),
		});
	}
}

if (failures.length > 0) {
	console.error(`KaTeX validation FAILED: ${failures.length} / ${items.length} expressions failed.`);
	for (const f of failures.slice(0, 30)) {
		console.error(`  [${f.ctx}] (display=${f.display}) ${f.expr}\n    -> ${f.error}`);
	}
	process.exit(1);
}

console.log(`KaTeX validation PASSED: ${items.length} / ${items.length} math expressions rendered cleanly.`);
