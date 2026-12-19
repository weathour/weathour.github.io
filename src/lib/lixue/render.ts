import katex from "katex";
import MarkdownIt from "markdown-it";

const BOOK_SLUG_TO_CODE: Record<string, string> = {
	"roots-1": "统",
	"roots-2": "存",
	"roots-3": "主",
	"roots-4": "真",
	"roots-5": "社",
	"roots-6": "价",
	"practice-1": "知",
	"practice-2": "研",
	"practice-3": "共",
	"expr-1": "中",
	"expr-2": "文",
	"expr-5": "表",
};

function unescapeHtmlEntities(str: string): string {
	return str
		.replace(/&quot;/g, '"')
		.replace(/&#x27;/gi, "'")
		.replace(/&#39;/g, "'")
		.replace(/&lt;/g, "<")
		.replace(/&gt;/g, ">")
		.replace(/&amp;/g, "&");
}

export function renderMathTex(tex: string, displayMode: boolean): string {
	try {
		return katex.renderToString(tex, {
			displayMode,
			throwOnError: false,
			strict: "ignore",
			trust: false,
		});
	} catch {
		const safe = tex
			.replace(/&/g, "&amp;")
			.replace(/</g, "&lt;")
			.replace(/>/g, "&gt;");
		return displayMode
			? `<code class="lx-math-fallback">$$${safe}$$</code>`
			: `<code class="lx-math-fallback">$${safe}$</code>`;
	}
}

/**
 * Compile build-time KaTeX math spans and ensure URL-safe term hrefs in compiled IR HTML.
 */
export function renderLixueHtml(rawHtml: string | null | undefined): string {
	if (!rawHtml) return "";

	// 1. Render display math spans
	let out = rawHtml.replace(
		/<span class="lx-math-display" data-math="([^"]*)">[\s\S]*?<\/span>/g,
		(_m, encodedTex: string) => {
			const tex = unescapeHtmlEntities(encodedTex);
			return `<div class="lx-math-block">${renderMathTex(tex, true)}</div>`;
		},
	);

	// 2. Render inline math spans
	out = out.replace(
		/<span class="lx-math-inline" data-math="([^"]*)">[\s\S]*?<\/span>/g,
		(_m, encodedTex: string) => {
			const tex = unescapeHtmlEntities(encodedTex);
			return `<span class="lx-math-rendered">${renderMathTex(tex, false)}</span>`;
		},
	);

	// 3. Ensure spaces in concept hrefs (e.g. 客体小 a, AI 腔) are cleanly URI-encoded
	out = out.replace(/href="(\/lixue\/c\/[^"]+)"/g, (_m, href: string) => {
		const termPart = href.replace(/^\/lixue\/c\//, "").replace(/\/$/, "");
		return `href="/lixue/c/${encodeURIComponent(termPart)}/"`;
	});

	return out;
}

const mdRenderer = new MarkdownIt({
	html: true,
	linkify: false,
	typographer: false,
});

/**
 * Render sanitized public Markdown documents (立学总纲, 诸学总图, 互证与改判, etc.)
 * with build-time KaTeX support and automatic popover attributes on /lixue/ proposition links.
 */
export function renderLixueMarkdown(markdown: string): string {
	// Stash display & inline math before markdown-it parses underscores/asterisks
	const mathTokens: string[] = [];
	const stashMath = (tex: string, displayMode: boolean): string => {
		const idx = mathTokens.length;
		const rendered = displayMode
			? `<div class="lx-math-block">${renderMathTex(tex, true)}</div>`
			: `<span class="lx-math-rendered">${renderMathTex(tex, false)}</span>`;
		mathTokens.push(rendered);
		return `@@LXMATH${idx}@@`;
	};

	let pre = markdown.replace(/\$\$([\s\S]+?)\$\$/g, (_m, tex: string) =>
		stashMath(tex.trim(), true),
	);
	pre = pre.replace(/(?<!\\)\$([^$\n]+?)\$/g, (_m, tex: string) =>
		stashMath(tex.trim(), false),
	);

	let html = mdRenderer.render(pre);

	// Restore math tokens
	html = html.replace(/@@LXMATH(\d+)@@/g, (_m, idxStr: string) => {
		return mathTokens[Number.parseInt(idxStr, 10)] ?? "";
	});

	// Enhance proposition links /lixue/t/<slug>/<ch>/#r<id> and /lixue/doc/appendix-1/#r<id> with data-node
	html = html.replace(
		/<a href="(\/lixue\/t\/([a-z0-9-]+)\/\d+\/#r(\d+\.\d+))">/g,
		(_m, href: string, slug: string, rid: string) => {
			const code = BOOK_SLUG_TO_CODE[slug];
			if (!code) return `<a href="${href}">`;
			return `<a class="lx-ref" href="${href}" data-node="${code}:${rid}">`;
		},
	);
	html = html.replace(
		/<a href="(\/lixue\/doc\/appendix-1\/#r(合\d+))">/g,
		(_m, href: string, rid: string) =>
			`<a class="lx-ref" href="${href}" data-node="合:${rid}">`,
	);

	// Wrap markdown tables for clean horizontal scrolling on mobile
	html = html.replace(/<table>/g, '<div class="lx-table-wrap"><table>');
	html = html.replace(/<\/table>/g, "</table></div>");

	// External links open cleanly in a new tab
	html = html.replace(
		/<a href="(https?:\/\/[^"]+)">/g,
		'<a href="$1" target="_blank" rel="noopener noreferrer" class="lx-ext-link">',
	);

	return html;
}
