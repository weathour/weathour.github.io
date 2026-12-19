<script lang="ts">
import { onMount } from "svelte";

interface Props {
	enabled?: boolean;
}

const { enabled: _enabled = true }: Props = $props();

interface PopoverNode {
	c: string;
	id: string;
	t: string;
	k: string;
	g: string;
	b: string;
	s: string;
	h: string;
}

interface PopoverSource {
	w: string;
	n: string;
	u: string;
	i: string;
}

interface PopoverPayload {
	nodes: Record<string, PopoverNode>;
	sources: Record<string, PopoverSource>;
}

interface SearchIndexData {
	nodes: Array<{
		globalId: string;
		bookSlug: string;
		code: string;
		id: string;
		kind: string;
		title: string;
		snippet: string;
		href: string;
	}>;
	terms: Array<{
		term: string;
		bookCount: number;
		isShared: boolean;
		primary: string;
	}>;
	tasks: Array<{
		bookSlug: string;
		bookCode: string;
		bookTitle: string;
		question: string;
		targets: string[];
	}>;
	works: Array<{
		work: string;
		author: string;
		count: number;
	}>;
}

interface SearchHit {
	badge: string;
	badgeTone: "accent" | "concept" | "method" | "muted";
	title: string;
	subtitle: string;
	href: string;
	canCompare?: boolean;
}

let searchOpen = $state(false);
let searchQuery = $state("");
let searchLoading = $state(false);
let searchData = $state<SearchIndexData | null>(null);
let pagefindHits = $state<SearchHit[]>([]);
let searchInputEl = $state<HTMLInputElement | null>(null);

let popoverData: PopoverPayload | null = null;
let popoverLoading: Promise<PopoverPayload | null> | null = null;

let activePopover = $state<{
	kind: "node" | "source";
	x: number;
	y: number;
	node?: PopoverNode & { globalId: string };
	source?: PopoverSource & { key: string };
} | null>(null);

let compareOpen = $state(false);
let compareTitle = $state("");
let compareHref = $state("");
let compareHtml = $state("");
let compareLoading = $state(false);
let compareError = $state("");
let compareBodyEl = $state<HTMLDivElement | null>(null);

let popoverHideTimer: ReturnType<typeof setTimeout> | null = null;
let pagefindDebounce: ReturnType<typeof setTimeout> | null = null;

async function ensurePopovers(): Promise<PopoverPayload | null> {
	if (popoverData) return popoverData;
	if (!popoverLoading) {
		popoverLoading = fetch("/lixue-data/popovers.json")
			.then((r) => (r.ok ? (r.json() as Promise<PopoverPayload>) : null))
			.then((d) => {
				popoverData = d;
				return d;
			})
			.catch(() => null);
	}
	return popoverLoading;
}

async function ensureSearchData(): Promise<void> {
	if (searchData || searchLoading) return;
	searchLoading = true;
	try {
		const res = await fetch("/lixue-data/search-index.json");
		if (res.ok) {
			searchData = (await res.json()) as SearchIndexData;
		}
	} finally {
		searchLoading = false;
	}
}

function openSearch(): void {
	searchOpen = true;
	void ensureSearchData();
	setTimeout(() => {
		searchInputEl?.focus();
	}, 20);
}

function closeSearch(): void {
	searchOpen = false;
}

function normalizeShorthand(q: string): string {
	return q.trim().replace(/\s+/g, "").replace("：", ":");
}

const instantHits = $derived.by((): SearchHit[] => {
	const raw = searchQuery.trim();
	if (!raw || !searchData) return [];
	const qLower = raw.toLowerCase();
	const qCompact = normalizeShorthand(raw);
	const out: SearchHit[] = [];

	// 1. Exact or prefix shorthand ID matches (e.g. 统12.10 / 统 12.10 / 存1.1)
	for (const n of searchData.nodes) {
		const codeId = `${n.code}${n.id}`;
		const colonId = n.globalId;
		if (
			codeId === qCompact ||
			colonId === qCompact ||
			codeId.startsWith(qCompact) ||
			n.title.toLowerCase().includes(qLower)
		) {
			out.push({
				badge: `${n.code} ${n.id} · ${n.kind}`,
				badgeTone: "accent",
				title: n.title,
				subtitle: n.snippet,
				href: n.href,
				canCompare: true,
			});
			if (out.length >= 10) break;
		}
	}

	// 2. Shared & glossary concept matches
	let termCount = 0;
	for (const t of searchData.terms) {
		if (t.term.toLowerCase().includes(qLower)) {
			out.push({
				badge: t.isShared ? `跨卷概念 · ${t.bookCount}卷` : "术语",
				badgeTone: "concept",
				title: t.term,
				subtitle: `首出主条：${t.primary}`,
				href: `/lixue/c/${encodeURIComponent(t.term)}/`,
			});
			termCount++;
			if (termCount >= 6) break;
		}
	}

	// 3. Task question matches
	let taskCount = 0;
	for (const tk of searchData.tasks) {
		if (tk.question.toLowerCase().includes(qLower)) {
			const first = tk.targets[0] ?? "";
			const targetNode = searchData.nodes.find((x) => x.globalId === first);
			out.push({
				badge: `任务索引 · ${tk.bookCode}`,
				badgeTone: "method",
				title: tk.question,
				subtitle: `${tk.bookTitle}（${tk.targets.map((x) => x.replace(":", " ")).join("、")}）`,
				href: targetNode ? targetNode.href : `/lixue/t/${tk.bookSlug}/`,
				canCompare: Boolean(targetNode),
			});
			taskCount++;
			if (taskCount >= 5) break;
		}
	}

	// 4. Primary work matches
	let workCount = 0;
	for (const w of searchData.works) {
		if (
			w.work.toLowerCase().includes(qLower) ||
			w.author.toLowerCase().includes(qLower)
		) {
			out.push({
				badge: `原典 · ${w.author}`,
				badgeTone: "muted",
				title: w.work,
				subtitle: `全体系引用 ${w.count} 处`,
				href: `/lixue/sources/?q=${encodeURIComponent(w.author)}`,
			});
			workCount++;
			if (workCount >= 4) break;
		}
	}

	return out;
});

async function queryPagefind(q: string): Promise<void> {
	const trimmed = q.trim();
	if (trimmed.length < 2) {
		pagefindHits = [];
		return;
	}
	if (typeof window === "undefined" || !window.pagefind?.search) {
		pagefindHits = [];
		return;
	}
	try {
		const res = await window.pagefind.search(trimmed, {
			filters: { section: "立学" },
		});
		const items = await Promise.all(
			res.results.slice(0, 8).map((r) => r.data()),
		);
		pagefindHits = items.map((item) => ({
			badge: "全文检索",
			badgeTone: "muted",
			title: item.meta?.title || item.url,
			subtitle: item.excerpt.replace(/<[^>]+>/g, ""),
			href: item.url,
			canCompare: true,
		}));
	} catch {
		pagefindHits = [];
	}
}

$effect(() => {
	if (typeof document !== "undefined") {
		document.body.classList.toggle("lx-compare-open", compareOpen);
	}
	return () => {
		if (typeof document !== "undefined") {
			document.body.classList.remove("lx-compare-open");
		}
	};
});

$effect(() => {
	const q = searchQuery;
	if (!searchOpen) return;
	if (pagefindDebounce) clearTimeout(pagefindDebounce);
	pagefindDebounce = setTimeout(() => {
		void queryPagefind(q);
	}, 220);
});

async function openComparePane(href: string, titleHint = ""): Promise<void> {
	activePopover = null;
	searchOpen = false;
	compareOpen = true;
	compareHref = href;
	compareTitle = titleHint || href;
	compareLoading = true;
	compareError = "";
	compareHtml = "";

	try {
		const urlObj = new URL(href, window.location.origin);
		const hash = urlObj.hash.replace(/^#/, "");
		const res = await fetch(urlObj.pathname + urlObj.search);
		if (!res.ok) {
			throw new Error(`HTTP ${res.status}`);
		}
		const htmlText = await res.text();
		const parser = new DOMParser();
		const doc = parser.parseFromString(htmlText, "text/html");
		const article = doc.querySelector("[data-lixue-article]");
		const h1 = doc.querySelector("h1")?.textContent?.trim();
		if (h1) compareTitle = titleHint ? `${titleHint} · ${h1}` : h1;
		if (!article) {
			throw new Error("未找到可并置的正文区域");
		}
		compareHtml = article.innerHTML;
		compareLoading = false;
		setTimeout(() => {
			if (!compareBodyEl) return;
			if (hash) {
				const target = compareBodyEl.querySelector(
					`[id="${CSS.escape(hash)}"]`,
				) as HTMLElement | null;
				if (target) {
					target.classList.add("is-highlighted");
					target.scrollIntoView({ behavior: "smooth", block: "start" });
					return;
				}
			}
			compareBodyEl.scrollTop = 0;
		}, 40);
	} catch (err) {
		compareLoading = false;
		compareError =
			err instanceof Error ? `载入失败：${err.message}` : "并置载入失败";
	}
}

function positionPopover(rect: DOMRect): { x: number; y: number } {
	const width = Math.min(window.innerWidth * 0.92, 384);
	let x = rect.left;
	if (x + width > window.innerWidth - 14) {
		x = Math.max(14, window.innerWidth - width - 14);
	}
	const preferBelow = rect.bottom + 10;
	const y =
		preferBelow + 210 > window.innerHeight
			? Math.max(64, rect.top - 210)
			: preferBelow;
	return { x, y };
}

function cancelHidePopover(): void {
	if (popoverHideTimer) {
		clearTimeout(popoverHideTimer);
		popoverHideTimer = null;
	}
}

function scheduleHidePopover(): void {
	cancelHidePopover();
	popoverHideTimer = setTimeout(() => {
		activePopover = null;
	}, 260);
}

onMount(() => {
	const onKeyDown = (e: KeyboardEvent) => {
		if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
			e.preventDefault();
			if (searchOpen) closeSearch();
			else openSearch();
		} else if (e.key === "Escape") {
			if (searchOpen) closeSearch();
			else if (activePopover) activePopover = null;
			else if (compareOpen) compareOpen = false;
		}
	};

	const onOpenSearchEvent = () => openSearch();
	const onOpenCompareEvent = (ev: Event) => {
		const ce = ev as CustomEvent<{ href: string; title?: string }>;
		if (ce.detail?.href) {
			void openComparePane(ce.detail.href, ce.detail.title ?? "");
		}
	};

	const showForTrigger = async (el: HTMLElement) => {
		cancelHidePopover();
		const data = await ensurePopovers();
		if (!data) return;
		const nodeId = el.getAttribute("data-node");
		const srcBook = el.getAttribute("data-src-book");
		const srcKey = el.getAttribute("data-src-key");
		const rect = el.getBoundingClientRect();
		const pos = positionPopover(rect);
		if (nodeId && data.nodes[nodeId]) {
			activePopover = {
				kind: "node",
				...pos,
				node: { ...data.nodes[nodeId], globalId: nodeId },
			};
		} else if (srcBook && srcKey) {
			const sk = `${srcBook}:${srcKey}`;
			if (data.sources[sk]) {
				activePopover = {
					kind: "source",
					...pos,
					source: { ...data.sources[sk], key: srcKey },
				};
			}
		}
	};

	const onMouseOver = (e: MouseEvent) => {
		const target = e.target as HTMLElement | null;
		const trigger = target?.closest(
			"[data-node], [data-src-key]",
		) as HTMLElement | null;
		if (trigger) {
			void showForTrigger(trigger);
		}
	};

	const onMouseOut = (e: MouseEvent) => {
		const target = e.target as HTMLElement | null;
		if (target?.closest("[data-node], [data-src-key]")) {
			scheduleHidePopover();
		}
	};

	const onClick = (e: MouseEvent) => {
		const target = e.target as HTMLElement | null;
		const cmpBtn = target?.closest("[data-compare-href]") as HTMLElement | null;
		if (cmpBtn) {
			e.preventDefault();
			const href = cmpBtn.getAttribute("data-compare-href");
			const title = cmpBtn.getAttribute("data-compare-title") ?? "";
			if (href) void openComparePane(href, title);
			return;
		}
		const srcBtn = target?.closest("[data-src-key]") as HTMLElement | null;
		if (srcBtn) {
			e.preventDefault();
			void showForTrigger(srcBtn);
		}
	};

	window.addEventListener("keydown", onKeyDown);
	window.addEventListener("lixue:open-search", onOpenSearchEvent);
	window.addEventListener("lixue:open-compare", onOpenCompareEvent);
	document.addEventListener("mouseover", onMouseOver);
	document.addEventListener("mouseout", onMouseOut);
	document.addEventListener("click", onClick);

	return () => {
		window.removeEventListener("keydown", onKeyDown);
		window.removeEventListener("lixue:open-search", onOpenSearchEvent);
		window.removeEventListener("lixue:open-compare", onOpenCompareEvent);
		document.removeEventListener("mouseover", onMouseOver);
		document.removeEventListener("mouseout", onMouseOut);
		document.removeEventListener("click", onClick);
	};
});
</script>

<!-- Floating In-Place Popover -->
{#if activePopover}
	<div
		class="lx-popover"
		style={`left:${activePopover.x}px; top:${activePopover.y}px;`}
		role="dialog"
		aria-label="原处预览"
		onmouseenter={cancelHidePopover}
		onmouseleave={scheduleHidePopover}
	>
		{#if activePopover.kind === "node" && activePopover.node}
			<div style="display:flex; align-items:center; justify-content:space-between; gap:0.5rem; margin-bottom:0.45rem;">
				<span class="lx-result-id">{activePopover.node.c} {activePopover.node.id} · {activePopover.node.k}</span>
				<span style="font-size:0.74rem; color:var(--lx-ink-faint);">{activePopover.node.b}</span>
			</div>
			<div style="font-family:var(--lx-font-serif); font-weight:700; font-size:0.98rem; margin-bottom:0.38rem;">
				{activePopover.node.t}
			</div>
			<p style="margin:0 0 0.7rem; color:var(--lx-ink-muted); font-family:var(--lx-font-serif); font-size:0.86rem; line-height:1.68;">
				{activePopover.node.s}{activePopover.node.s.length >= 195 ? "…" : ""}
			</p>
			<div style="display:flex; align-items:center; justify-content:space-between; gap:0.5rem; padding-top:0.5rem; border-top:1px solid var(--lx-border);">
				<a
					href={activePopover.node.h}
					class="lx-mini-btn"
					style="color:var(--lx-accent); border-color:var(--lx-accent-border);"
				>
					跳至原处 →
				</a>
				<button
					type="button"
					class="lx-mini-btn"
					onclick={() =>
						openComparePane(
							activePopover!.node!.h,
							`${activePopover!.node!.c} ${activePopover!.node!.id} · ${activePopover!.node!.t}`,
						)
					}
				>
					右侧并置展开 ⇄
				</button>
			</div>
		{:else if activePopover.kind === "source" && activePopover.source}
			<div style="display:flex; align-items:center; justify-content:space-between; gap:0.5rem; margin-bottom:0.4rem;">
				<span class="lx-result-id">原典 [{activePopover.source.key}]</span>
				<button
					type="button"
					class="lx-mini-btn"
					onclick={() => {
						activePopover = null;
					}}
				>
					关闭
				</button>
			</div>
			<div style="font-family:var(--lx-font-serif); font-weight:700; font-size:0.95rem; margin-bottom:0.35rem;">
				{activePopover.source.w}
			</div>
			{#if activePopover.source.n}
				<p style="margin:0 0 0.65rem; color:var(--lx-ink-muted); font-size:0.83rem;">
					{activePopover.source.n}
				</p>
			{/if}
			<div style="display:flex; gap:0.45rem; flex-wrap:wrap;">
				{#if activePopover.source.i}
					<a href={`/lixue/t/${activePopover.source.i}/`} class="lx-mini-btn">
						打开所引本系著作 →
					</a>
				{:else if activePopover.source.u}
					<a
						href={activePopover.source.u}
						target="_blank"
						rel="noopener noreferrer"
						class="lx-mini-btn"
					>
						查看原典出处 ↗
					</a>
				{/if}
				<a href="/lixue/sources/" class="lx-mini-btn">全库原典谱系</a>
			</div>
		{/if}
	</div>
{/if}

<!-- On-Demand Right-Hand Side-by-Side Comparison Pane -->
{#if compareOpen}
	<aside class="lx-compare-drawer" aria-label="右侧并置对读窗格">
		<div class="lx-compare-header">
			<div style="min-width:0;">
				<div style="font-size:0.72rem; color:var(--lx-accent); font-weight:600; letter-spacing:0.06em;">
					并置对读窗格
				</div>
				<div style="font-family:var(--lx-font-serif); font-weight:700; font-size:0.95rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
					{compareTitle}
				</div>
			</div>
			<div style="display:flex; align-items:center; gap:0.4rem; flex-shrink:0;">
				<a href={compareHref} class="lx-mini-btn">整页打开 →</a>
				<button
					type="button"
					class="lx-mini-btn"
					onclick={() => {
						compareOpen = false;
					}}
				>
					关闭 ✕
				</button>
			</div>
		</div>
		<div class="lx-compare-body" bind:this={compareBodyEl}>
			{#if compareLoading}
				<p style="color:var(--lx-ink-muted); font-size:0.88rem;">正在载入对照正文…</p>
			{:else if compareError}
				<p style="color:var(--lx-revise); font-size:0.88rem;">{compareError}</p>
			{:else}
				<div class="lx-prose">
					{@html compareHtml}
				</div>
			{/if}
		</div>
	</aside>
{/if}

<!-- Unified Command-K Search Modal -->
{#if searchOpen}
	<div
		class="lx-modal-backdrop"
		role="dialog"
		aria-modal="true"
		aria-label="立学统一检索"
		onclick={(e) => {
			if (e.target === e.currentTarget) closeSearch();
		}}
		onkeydown={(e) => {
			if (e.key === "Escape") closeSearch();
		}}
		tabindex="-1"
	>
		<div class="lx-modal">
			<div class="lx-modal-input-wrap">
				<span style="color:var(--lx-accent); font-weight:700;">⌕</span>
				<input
					bind:this={searchInputEl}
					bind:value={searchQuery}
					type="search"
					class="lx-modal-input"
					placeholder="输入编号（如 统 12.10、主 1.1）、概念（剩余享乐）、任务问题或思想家…"
				/>
				<button type="button" class="lx-mini-btn" onclick={closeSearch}>Esc</button>
			</div>
			<div class="lx-modal-results">
				{#if !searchQuery.trim()}
					<div style="padding:0.75rem 0.6rem; font-size:0.84rem; color:var(--lx-ink-muted);">
						<div style="font-weight:600; margin-bottom:0.5rem; color:var(--lx-ink);">常用直达示例</div>
						<div style="display:flex; flex-wrap:wrap; gap:0.4rem;">
							{#each ["统 12.10", "存 1.1", "主 1.1", "社 8.16", "价 6.10", "剩余享乐", "对象化", "共同自由", "马克思", "拉康"] as sample}
								<button
									type="button"
									class="lx-chip"
									onclick={() => {
										searchQuery = sample;
									}}
								>
									{sample}
								</button>
							{/each}
						</div>
					</div>
				{:else if searchLoading}
					<div style="padding:1rem; font-size:0.85rem; color:var(--lx-ink-muted);">正在载入立学索引…</div>
				{:else if instantHits.length === 0 && pagefindHits.length === 0}
					<div style="padding:1.2rem 0.8rem; font-size:0.86rem; color:var(--lx-ink-muted);">
						未找到匹配项。可尝试缩短关键词、输入卷号命题（如 <code>社 8.16</code>）或概念名。
					</div>
				{:else}
					{#each instantHits as hit}
						<div class="lx-search-row">
							<div style="display:flex; align-items:center; justify-content:space-between; gap:0.5rem;">
								<a href={hit.href} onclick={closeSearch} style="font-weight:600; font-size:0.92rem; color:var(--lx-ink);">
									<span class="lx-chip" style="margin-right:0.4rem;">{hit.badge}</span>
									{hit.title}
								</a>
								{#if hit.canCompare}
									<button
										type="button"
										class="lx-mini-btn"
										onclick={() => openComparePane(hit.href, hit.title)}
									>
										并置 ⇄
									</button>
								{/if}
							</div>
							<div style="font-size:0.78rem; color:var(--lx-ink-muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
								{hit.subtitle}
							</div>
						</div>
					{/each}

					{#if pagefindHits.length > 0}
						<div style="font-size:0.73rem; font-weight:700; color:var(--lx-ink-faint); padding:0.55rem 0.7rem 0.2rem; border-top:1px solid var(--lx-border); margin-top:0.35rem;">
							全书正文检索（Pagefind）
						</div>
						{#each pagefindHits as hit}
							<div class="lx-search-row">
								<div style="display:flex; align-items:center; justify-content:space-between; gap:0.5rem;">
									<a href={hit.href} onclick={closeSearch} style="font-weight:600; font-size:0.88rem; color:var(--lx-ink);">
										{hit.title}
									</a>
									<button
										type="button"
										class="lx-mini-btn"
										onclick={() => openComparePane(hit.href, hit.title)}
									>
										并置 ⇄
									</button>
								</div>
								<div style="font-size:0.77rem; color:var(--lx-ink-muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
									{hit.subtitle}
								</div>
							</div>
						{/each}
					{/if}
				{/if}
			</div>
		</div>
	</div>
{/if}
