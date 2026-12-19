<script lang="ts">
import { onMount } from "svelte";
import type {
	ConceptEntry,
	TopologyData,
	TopologyEdge,
	TopologyNode,
} from "@/lib/lixue/types";

interface Props {
	topology: TopologyData;
	topConcepts: ConceptEntry[];
}

const { topology, topConcepts }: Props = $props();

let selectedNodeId = $state<string | null>(null);
let hoveredNodeId = $state<string | null>(null);
let activeConcept = $state<string | null>(null);
let showDerive = $state(true);
let showRevise = $state(true);
let showConceptWeb = $state(false);

const nodeMap = $derived.by(() => {
	const m = new Map<string, TopologyNode>();
	for (const n of topology.nodes) m.set(n.id, n);
	return m;
});

const activeConceptObj = $derived.by((): ConceptEntry | null => {
	if (!activeConcept) return null;
	return topConcepts.find((c) => c.term === activeConcept) ?? null;
});

const conceptBookIds = $derived.by((): Set<string> => {
	const s = new Set<string>();
	if (activeConceptObj) {
		for (const b of activeConceptObj.books) s.add(b.bookSlug);
	}
	return s;
});

const focusNodeId = $derived(
	hoveredNodeId ?? (activeConcept ? null : selectedNodeId),
);

const connectedIds = $derived.by((): Set<string> => {
	const set = new Set<string>();
	if (activeConcept) {
		for (const id of conceptBookIds) set.add(id);
		return set;
	}
	if (!focusNodeId) return set;
	set.add(focusNodeId);
	for (const e of topology.edges) {
		if (
			e.type === "concept" &&
			!showConceptWeb &&
			focusNodeId !== selectedNodeId &&
			!hoveredNodeId
		) {
			continue;
		}
		if (e.from === focusNodeId) set.add(e.to);
		if (e.to === focusNodeId) set.add(e.from);
	}
	return set;
});

const selectedNode = $derived(
	selectedNodeId ? (nodeMap.get(selectedNodeId) ?? null) : null,
);

const selectedLineage = $derived.by(() => {
	const id = selectedNode?.id ?? "";
	const upstreamDerive: Array<{ node: TopologyNode; label: string }> = [];
	const downstreamDerive: Array<{ node: TopologyNode; label: string }> = [];
	const reviseIncoming: Array<{ node: TopologyNode; label: string }> = [];
	const reviseOutgoing: Array<{ node: TopologyNode; label: string }> = [];
	const conceptPeers: Array<{
		node: TopologyNode;
		weight: number;
		concepts: string[];
	}> = [];
	if (!id) {
		return {
			upstreamDerive,
			downstreamDerive,
			reviseIncoming,
			reviseOutgoing,
			conceptPeers,
		};
	}

	for (const e of topology.edges) {
		if (e.type === "derive") {
			if (e.to === id) {
				const n = nodeMap.get(e.from);
				if (n) upstreamDerive.push({ node: n, label: e.label });
			} else if (e.from === id) {
				const n = nodeMap.get(e.to);
				if (n) downstreamDerive.push({ node: n, label: e.label });
			}
		} else if (e.type === "revise") {
			if (e.to === id) {
				const n = nodeMap.get(e.from);
				if (n) reviseIncoming.push({ node: n, label: e.label });
			} else if (e.from === id) {
				const n = nodeMap.get(e.to);
				if (n) reviseOutgoing.push({ node: n, label: e.label });
			}
		} else if (e.type === "concept") {
			if (e.from === id || e.to === id) {
				const other = nodeMap.get(e.from === id ? e.to : e.from);
				if (other) {
					conceptPeers.push({
						node: other,
						weight: e.weight ?? 0,
						concepts: e.concepts ?? [],
					});
				}
			}
		}
	}

	conceptPeers.sort((a, b) => b.weight - a.weight);

	return {
		upstreamDerive,
		downstreamDerive,
		reviseIncoming,
		reviseOutgoing,
		conceptPeers,
	};
});

function nodeDims(n: TopologyNode): { w: number; h: number } {
	if (n.kind === "root") return { w: 224, h: 46 };
	if (n.kind === "root-book") return { w: 182, h: 52 };
	if (n.kind === "frozen-book") return { w: 152, h: 40 };
	if (n.kind === "reserved") return { w: 192, h: 48 };
	if (n.kind === "synthesis") return { w: 154, h: 44 };
	return { w: 168, h: 48 };
}

function edgePath(e: TopologyEdge): string {
	const a = nodeMap.get(e.from);
	const b = nodeMap.get(e.to);
	if (!a || !b) return "";
	const da = nodeDims(a);
	const db = nodeDims(b);

	if (e.type === "revise") {
		const sx = a.x;
		const sy = a.y - da.h / 2;
		const tx = b.x;
		const ty = b.y + db.h / 2;
		const dx = tx - sx;
		const bow = Math.abs(dx) < 80 ? 72 : dx * 0.24;
		const cx1 = sx + bow;
		const cy1 = sy - 68;
		const cx2 = tx + bow * 0.65;
		const cy2 = ty + 62;
		return `M ${sx} ${sy} C ${cx1} ${cy1}, ${cx2} ${cy2}, ${tx} ${ty}`;
	}

	if (e.type === "concept") {
		const mx = (a.x + b.x) / 2;
		const my = (a.y + b.y) / 2;
		const sameRow = Math.abs(a.y - b.y) < 35;
		const lift = sameRow ? -46 : 0;
		const shift = sameRow ? 0 : a.x < b.x ? 24 : -24;
		return `M ${a.x} ${a.y} Q ${mx + shift} ${my + lift}, ${b.x} ${b.y}`;
	}

	const sx = a.x;
	const sy = a.y + da.h / 2;
	const tx = b.x;
	const ty = b.y - db.h / 2;
	const midY = (sy + ty) / 2;
	return `M ${sx} ${sy} C ${sx} ${midY}, ${tx} ${midY}, ${tx} ${ty}`;
}

function edgeIsHighlighted(e: TopologyEdge): boolean {
	if (activeConcept) {
		return (
			e.type === "concept" &&
			conceptBookIds.has(e.from) &&
			conceptBookIds.has(e.to) &&
			(e.concepts?.includes(activeConcept) ?? false)
		);
	}
	if (!focusNodeId) return false;
	return e.from === focusNodeId || e.to === focusNodeId;
}

function edgeOpacity(e: TopologyEdge): number {
	if (e.type === "derive" && !showDerive) return 0;
	if (e.type === "revise" && !showRevise) return 0;
	if (activeConcept) {
		if (e.type === "concept") {
			return edgeIsHighlighted(e) ? 0.92 : 0.03;
		}
		return conceptBookIds.has(e.from) && conceptBookIds.has(e.to) ? 0.42 : 0.05;
	}
	if (!focusNodeId) {
		if (e.type === "concept") return showConceptWeb ? 0.34 : 0.05;
		if (e.type === "revise") return 0.72;
		return 0.44;
	}
	if (e.type === "concept") {
		if (edgeIsHighlighted(e)) return 0.85;
		return showConceptWeb ? 0.3 : 0.05;
	}
	if (edgeIsHighlighted(e)) return 0.95;
	return 0.12;
}

function nodeOpacity(n: TopologyNode): number {
	if (activeConcept) {
		return conceptBookIds.has(n.id) ? 1 : 0.2;
	}
	if (!focusNodeId) return 1;
	return connectedIds.has(n.id) ? 1 : 0.24;
}

function selectNode(id: string): void {
	activeConcept = null;
	selectedNodeId = selectedNodeId === id ? null : id;
}

function toggleConcept(term: string): void {
	selectedNodeId = null;
	activeConcept = activeConcept === term ? null : term;
}

onMount(() => {
	const params = new URLSearchParams(window.location.search);
	const reqNode = params.get("node");
	if (reqNode && topology.nodes.some((n) => n.id === reqNode)) {
		selectedNodeId = reqNode;
	}
	const reqConcept = params.get("concept");
	if (reqConcept && topConcepts.some((c) => c.term === reqConcept)) {
		activeConcept = reqConcept;
	}
});
</script>

<div class="lx-map-shell">
	<!-- Single Clean Toolbar: Edge Filters + Core Concept Pills -->
	<div class="lx-map-bar">
		<div class="lx-layer-pills" aria-label="切换脉络层级">
			<button
				type="button"
				class="lx-edge-pill"
				class:is-on={showDerive}
				onclick={() => {
					showDerive = !showDerive;
				}}
			>
				<span class="lx-swatch is-derive"></span>
				展开
			</button>
			<button
				type="button"
				class="lx-edge-pill"
				class:is-on={showRevise}
				onclick={() => {
					showRevise = !showRevise;
				}}
			>
				<span class="lx-swatch is-revise"></span>
				改判
			</button>
			<button
				type="button"
				class="lx-edge-pill"
				class:is-on={showConceptWeb}
				onclick={() => {
					showConceptWeb = !showConceptWeb;
				}}
			>
				<span class="lx-swatch is-concept"></span>
				概念网
			</button>
		</div>

		<div class="lx-concept-strip" aria-label="按核心概念点亮脉络">
			{#each topConcepts as c}
				<button
					type="button"
					class="lx-concept-pill"
					class:is-active={activeConcept === c.term}
					onclick={() => toggleConcept(c.term)}
				>
					{c.term}
				</button>
			{/each}
			{#if activeConcept || selectedNodeId}
				<button
					type="button"
					class="lx-concept-pill is-reset"
					onclick={() => {
						activeConcept = null;
						selectedNodeId = null;
					}}
				>
					重置
				</button>
			{:else}
				<a href="/lixue/c/" class="lx-concept-pill is-more">全部 →</a>
			{/if}
		</div>
	</div>

	<!-- Airy Gallery-Style 4-Layer Tree + Directed Web SVG -->
	<div class="lx-svg-wrap">
		<svg
			viewBox={`0 0 ${topology.viewBox.width} ${topology.viewBox.height}`}
			class="lx-topo-svg"
			role="img"
			aria-label="立学四层树网体系脉络图"
		>
			<defs>
				<filter id="lx-node-shadow" x="-12%" y="-16%" width="124%" height="140%">
					<feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.07" />
				</filter>
				<marker
					id="arrow-derive"
					viewBox="0 0 10 10"
					refX="8.5"
					refY="5"
					markerWidth="5.2"
					markerHeight="5.2"
					orient="auto-start-reverse"
				>
					<path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="var(--lx-accent)" />
				</marker>
				<marker
					id="arrow-revise"
					viewBox="0 0 10 10"
					refX="8.5"
					refY="5"
					markerWidth="5.8"
					markerHeight="5.8"
					orient="auto-start-reverse"
				>
					<path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="var(--lx-revise)" />
				</marker>
			</defs>

			<!-- Whisper-Quiet Hairline Tier Dividers (No Heavy Visio Boxes!) -->
			<g class="lx-tier-guides">
				<text x="20" y="68" class="lx-tier-tag">总根</text>

				<line x1="16" y1="114" x2="1184" y2="114" class="lx-tier-line" />
				<text x="20" y="138" class="lx-tier-tag">哲学根基</text>

				<line x1="16" y1="418" x2="1184" y2="418" class="lx-tier-line" />
				<text x="20" y="442" class="lx-tier-tag">已成诸学</text>

				<line x1="16" y1="650" x2="1184" y2="650" class="lx-tier-line" />
				<text x="20" y="674" class="lx-tier-tag">留位</text>
			</g>

			<!-- Edges -->
			<g class="lx-edges-layer">
				{#each topology.edges.filter((e) => e.type === "concept") as e}
					{@const op = edgeOpacity(e)}
					{#if op > 0}
						<path
							d={edgePath(e)}
							fill="none"
							stroke="var(--lx-concept)"
							stroke-width={edgeIsHighlighted(e) ? 2 : 1.1}
							stroke-dasharray="4 4"
							opacity={op}
							style="transition: opacity 160ms ease, stroke-width 160ms ease;"
						>
							<title>{e.label}</title>
						</path>
					{/if}
				{/each}

				{#each topology.edges.filter((e) => e.type === "derive") as e}
					{@const op = edgeOpacity(e)}
					{#if op > 0}
						<path
							d={edgePath(e)}
							fill="none"
							stroke="var(--lx-accent)"
							stroke-width={edgeIsHighlighted(e) ? 2.1 : 1.2}
							marker-end={edgeIsHighlighted(e) ? "url(#arrow-derive)" : undefined}
							opacity={op}
							style="transition: opacity 160ms ease, stroke-width 160ms ease;"
						>
							<title>{e.label}</title>
						</path>
					{/if}
				{/each}

				{#each topology.edges.filter((e) => e.type === "revise") as e}
					{@const op = edgeOpacity(e)}
					{#if op > 0}
						<path
							d={edgePath(e)}
							fill="none"
							stroke="var(--lx-revise)"
							stroke-width={edgeIsHighlighted(e) ? 2.2 : 1.35}
							stroke-dasharray="6 3"
							marker-end="url(#arrow-revise)"
							opacity={op}
							style="transition: opacity 160ms ease, stroke-width 160ms ease;"
						>
							<title>逆向改判：{e.label}</title>
						</path>
					{/if}
				{/each}
			</g>

			<!-- Nodes -->
			<g class="lx-nodes-layer">
				{#each topology.nodes as n}
					{@const d = nodeDims(n)}
					{@const isSelected = !activeConcept && selectedNodeId === n.id}
					{@const isConceptHit = Boolean(activeConcept && conceptBookIds.has(n.id))}
					<g
						class="lx-node"
						class:is-selected={isSelected || isConceptHit}
						class:is-root={n.kind === "root"}
						class:is-root-book={n.kind === "root-book"}
						class:is-frozen={n.kind === "frozen-book"}
						class:is-reserved={n.kind === "reserved"}
						class:is-synthesis={n.kind === "synthesis"}
						transform={`translate(${n.x - d.w / 2}, ${n.y - d.h / 2})`}
						opacity={nodeOpacity(n)}
						role="button"
						tabindex="0"
						aria-label={`${n.short} ${n.label}`}
						onclick={() => selectNode(n.id)}
						onkeydown={(ev) => {
							if (ev.key === "Enter" || ev.key === " ") {
								ev.preventDefault();
								selectNode(n.id);
							}
						}}
						onmouseenter={() => {
							hoveredNodeId = n.id;
						}}
						onmouseleave={() => {
							hoveredNodeId = null;
						}}
					>
						<rect
							width={d.w}
							height={d.h}
							rx="10"
							class="lx-node-box"
							filter={n.kind === "reserved" || n.kind === "frozen-book" ? undefined : "url(#lx-node-shadow)"}
						/>
						<text
							x={d.w / 2}
							y={d.h / 2 - 5}
							text-anchor="middle"
							class="lx-node-short"
						>
							{n.short}
						</text>
						<text
							x={d.w / 2}
							y={d.h / 2 + 13}
							text-anchor="middle"
							class="lx-node-label"
						>
							{n.label}
						</text>
					</g>
				{/each}
			</g>
		</svg>
	</div>

	<!-- Quiet Inspector (Only Expands When a Node or Concept is Selected!) -->
	{#if activeConceptObj}
		<div class="lx-inspector">
			<div class="lx-inspector-head">
				<div>
					<span class="lx-kicker-mini">跨卷概念 · 贯穿 {activeConceptObj.bookCount} 卷</span>
					<h2 class="lx-inspector-title">「{activeConceptObj.term}」</h2>
				</div>
				<a
					href={`/lixue/c/${encodeURIComponent(activeConceptObj.term)}/`}
					class="lx-primary-btn"
				>
					完整概念谱系 →
				</a>
			</div>

			<div class="lx-concept-chain">
				{#each activeConceptObj.books as b, idx}
					<a href={b.href} class="lx-chain-step">
						<div class="lx-chain-meta">
							<span class="lx-result-id">{b.bookCode} {b.bookRoman}</span>
							<span class="lx-chain-book">{b.bookTitle}</span>
						</div>
						<div class="lx-chain-title">{b.primaryTitle}</div>
					</a>
					{#if idx < activeConceptObj.books.length - 1}
						<span class="lx-chain-arrow" aria-hidden="true">→</span>
					{/if}
				{/each}
			</div>
		</div>
	{:else if selectedNode}
		<div class="lx-inspector">
			<div class="lx-inspector-head">
				<div>
					<span class="lx-kicker-mini">
						{selectedNode.short}
						{#if selectedNode.status === "frozen"} · 暂冻留位{/if}
						{#if selectedNode.status === "reserved"} · 留位学部{/if}
					</span>
					<h2 class="lx-inspector-title">{selectedNode.label}</h2>
					<p class="lx-inspector-q">{selectedNode.question}</p>
				</div>
				{#if selectedNode.status !== "frozen"}
					<div style="display:flex; gap:0.45rem; flex-wrap:wrap; flex-shrink:0;">
						<a href={selectedNode.href} class="lx-primary-btn">进入阅读 →</a>
						{#if selectedNode.kind === "root-book" || selectedNode.kind === "discipline-book"}
							<a href={`${selectedNode.href}intro/`} class="lx-secondary-btn">总论连读</a>
						{/if}
					</div>
				{:else}
					<span class="lx-kicker-mini">暂冻，仅保留书系位置</span>
				{/if}
			</div>

			<div class="lx-lineage-grid">
				{#if selectedLineage.upstreamDerive.length > 0}
					<div class="lx-lineage-col">
						<div class="lx-col-heading">← 上游所据</div>
						{#each selectedLineage.upstreamDerive as item}
							<button type="button" class="lx-rel-item" onclick={() => selectNode(item.node.id)}>
								<span class="lx-rel-name">{item.node.short} · {item.node.label}</span>
								<span class="lx-rel-note">{item.label}</span>
							</button>
						{/each}
					</div>
				{/if}

				{#if selectedLineage.downstreamDerive.length > 0}
					<div class="lx-lineage-col">
						<div class="lx-col-heading">→ 向下展开</div>
						{#each selectedLineage.downstreamDerive as item}
							<button type="button" class="lx-rel-item" onclick={() => selectNode(item.node.id)}>
								<span class="lx-rel-name">{item.node.short} · {item.node.label}</span>
								<span class="lx-rel-note">{item.label}</span>
							</button>
						{/each}
					</div>
				{/if}

				{#if selectedLineage.reviseIncoming.length > 0 || selectedLineage.reviseOutgoing.length > 0}
					<div class="lx-lineage-col">
						<div class="lx-col-heading" style="color:var(--lx-revise);">↺ 逆向改判</div>
						{#each selectedLineage.reviseIncoming as item}
							<button type="button" class="lx-rel-item" onclick={() => selectNode(item.node.id)}>
								<span class="lx-rel-name">受改自 {item.node.short} · {item.node.label}</span>
								<span class="lx-rel-note">{item.label}</span>
							</button>
						{/each}
						{#each selectedLineage.reviseOutgoing as item}
							<button type="button" class="lx-rel-item" onclick={() => selectNode(item.node.id)}>
								<span class="lx-rel-name">回改 {item.node.short} · {item.node.label}</span>
								<span class="lx-rel-note">{item.label}</span>
							</button>
						{/each}
					</div>
				{/if}

				{#if selectedLineage.conceptPeers.length > 0}
					<div class="lx-lineage-col">
						<div class="lx-col-heading" style="color:var(--lx-concept);">⇄ 概念互通</div>
						{#each selectedLineage.conceptPeers.slice(0, 4) as peer}
							<button type="button" class="lx-rel-item" onclick={() => selectNode(peer.node.id)}>
								<span class="lx-rel-name">{peer.node.short} · {peer.node.label}</span>
								<span class="lx-rel-note">{peer.concepts.slice(0, 5).join("、")}</span>
							</button>
						{/each}
					</div>
				{/if}
			</div>
		</div>
	{:else}
		<div class="lx-hint-bar">
			点击图中任一节点查看上下游脉络与入口，或点选上方概念点亮跨卷线索。
		</div>
	{/if}
</div>

<style>
	.lx-map-shell {
		display: flex;
		flex-direction: column;
		gap: 0.75rem;
	}

	.lx-map-bar {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 0.65rem 1rem;
		flex-wrap: wrap;
	}

	.lx-layer-pills {
		display: inline-flex;
		align-items: center;
		gap: 0.35rem;
	}

	.lx-edge-pill {
		display: inline-flex;
		align-items: center;
		gap: 0.38rem;
		padding: 0.24rem 0.62rem;
		border-radius: 999px;
		border: 1px solid var(--lx-border);
		background: transparent;
		color: var(--lx-ink-faint);
		font-size: 0.78rem;
		cursor: pointer;
		transition: all 130ms ease;
	}

	.lx-edge-pill.is-on {
		background: var(--lx-surface-subtle);
		border-color: var(--lx-border-strong);
		color: var(--lx-ink);
	}

	.lx-swatch {
		display: inline-block;
		width: 1rem;
		height: 0;
		border-top-width: 2px;
	}

	.lx-swatch.is-derive {
		border-top-style: solid;
		border-top-color: var(--lx-accent);
	}

	.lx-swatch.is-revise {
		border-top-style: dashed;
		border-top-color: var(--lx-revise);
	}

	.lx-swatch.is-concept {
		border-top-style: dotted;
		border-top-color: var(--lx-concept);
	}

	.lx-concept-strip {
		display: flex;
		align-items: center;
		gap: 0.3rem;
		flex-wrap: wrap;
	}

	.lx-concept-pill {
		display: inline-flex;
		align-items: center;
		padding: 0.22rem 0.6rem;
		border-radius: 999px;
		border: 1px solid transparent;
		background: var(--lx-surface-subtle);
		color: var(--lx-ink-muted);
		font-size: 0.78rem;
		cursor: pointer;
		transition: all 130ms ease;
	}

	.lx-concept-pill:hover {
		background: var(--lx-concept-soft);
		color: var(--lx-concept);
	}

	.lx-concept-pill.is-active {
		background: var(--lx-concept);
		color: #ffffff;
	}

	.lx-concept-pill.is-reset {
		border-color: var(--lx-border-strong);
		color: var(--lx-ink);
	}

	.lx-concept-pill.is-more {
		background: transparent;
		color: var(--lx-ink-faint);
	}

	.lx-concept-pill.is-more:hover {
		color: var(--lx-accent);
		background: var(--btn-plain-bg-hover);
	}

	.lx-svg-wrap {
		background: var(--lx-surface-subtle);
		border: 1px solid var(--lx-border);
		border-radius: 0.85rem;
		overflow-x: auto;
		padding: 0.35rem 0.25rem;
	}

	.lx-topo-svg {
		width: 100%;
		min-width: 680px;
		height: auto;
		display: block;
	}

	@media (min-width: 720px) {
		.lx-topo-svg {
			min-width: 0;
		}
	}

	.lx-tier-line {
		stroke: var(--lx-border-strong);
		stroke-width: 1;
		stroke-dasharray: 3 5;
		opacity: 0.5;
	}

	.lx-tier-tag {
		font-family: var(--lx-font-sans);
		font-size: 11px;
		font-weight: 600;
		fill: var(--lx-ink-faint);
		letter-spacing: 0.08em;
	}

	.lx-node {
		cursor: pointer;
		transition: opacity 160ms ease;
		outline: none;
	}

	.lx-node-box {
		fill: var(--card-bg);
		stroke: var(--lx-border-strong);
		stroke-width: 1.15;
		transition: stroke 140ms ease, stroke-width 140ms ease, fill 140ms ease;
	}

	.lx-node:hover .lx-node-box {
		stroke: var(--lx-accent);
	}

	.lx-node.is-root .lx-node-box {
		fill: var(--lx-accent-solid);
		stroke: var(--lx-accent-solid);
	}

	.lx-node.is-root .lx-node-short,
	.lx-node.is-root .lx-node-label {
		fill: var(--lx-accent-ink);
	}

	.lx-node.is-root-book .lx-node-box {
		stroke: var(--lx-accent-border);
		stroke-width: 1.5;
	}

	.lx-node.is-reserved .lx-node-box {
		stroke-dasharray: 4 4;
		stroke: var(--lx-border-strong);
		fill: transparent;
	}

	.lx-node.is-frozen .lx-node-box {
		stroke-dasharray: 2 3;
		stroke: var(--lx-border);
		fill: transparent;
	}

	.lx-node.is-synthesis .lx-node-box {
		stroke: var(--lx-concept-border);
	}

	.lx-node.is-selected .lx-node-box {
		stroke: var(--lx-accent-solid);
		stroke-width: 2.3;
	}

	.lx-node-short {
		font-family: var(--lx-font-mono);
		font-size: 10px;
		font-weight: 600;
		fill: var(--lx-accent);
	}

	.lx-node.is-reserved .lx-node-short,
	.lx-node.is-frozen .lx-node-short {
		fill: var(--lx-ink-faint);
	}

	.lx-node-label {
		font-family: var(--lx-font-serif);
		font-size: 13px;
		font-weight: 700;
		fill: var(--lx-ink);
	}

	.lx-node.is-frozen .lx-node-label {
		fill: var(--lx-ink-muted);
		font-size: 11.5px;
		font-weight: 500;
	}

	.lx-hint-bar {
		text-align: center;
		font-size: 0.8rem;
		color: var(--lx-ink-faint);
		padding: 0.25rem 0 0.1rem;
	}

	.lx-inspector {
		background: var(--lx-surface-subtle);
		border: 1px solid var(--lx-border);
		border-radius: 0.85rem;
		padding: 1rem 1.2rem;
	}

	.lx-inspector-head {
		display: flex;
		align-items: flex-start;
		justify-content: space-between;
		gap: 0.9rem;
		flex-wrap: wrap;
	}

	.lx-kicker-mini {
		font-size: 0.75rem;
		font-weight: 600;
		color: var(--lx-accent);
	}

	.lx-inspector-title {
		font-family: var(--lx-font-serif);
		font-size: 1.22rem;
		margin: 0.12rem 0 0;
		color: var(--lx-ink);
	}

	.lx-inspector-q {
		margin: 0.3rem 0 0;
		font-size: 0.88rem;
		color: var(--lx-ink-muted);
	}

	.lx-primary-btn {
		display: inline-flex;
		align-items: center;
		padding: 0.42rem 0.9rem;
		border-radius: 0.55rem;
		background: var(--lx-accent-solid);
		color: var(--lx-accent-ink) !important;
		font-size: 0.82rem;
		font-weight: 600;
	}

	.lx-secondary-btn {
		display: inline-flex;
		align-items: center;
		padding: 0.42rem 0.82rem;
		border-radius: 0.55rem;
		background: var(--btn-regular-bg);
		color: var(--lx-accent) !important;
		font-size: 0.82rem;
		font-weight: 600;
	}

	.lx-lineage-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
		gap: 0.85rem;
		margin-top: 0.9rem;
		padding-top: 0.85rem;
		border-top: 1px dashed var(--lx-border);
	}

	.lx-lineage-col {
		display: flex;
		flex-direction: column;
		gap: 0.35rem;
	}

	.lx-col-heading {
		font-size: 0.74rem;
		font-weight: 700;
		color: var(--lx-accent);
		margin-bottom: 0.1rem;
	}

	.lx-rel-item {
		text-align: left;
		display: flex;
		flex-direction: column;
		gap: 0.12rem;
		padding: 0.44rem 0.62rem;
		border-radius: 0.5rem;
		border: 1px solid var(--lx-border);
		background: var(--card-bg);
		cursor: pointer;
		transition: border-color 120ms ease;
	}

	.lx-rel-item:hover {
		border-color: var(--lx-accent-border);
	}

	.lx-rel-name {
		font-size: 0.82rem;
		font-weight: 600;
		color: var(--lx-ink);
	}

	.lx-rel-note {
		font-size: 0.75rem;
		color: var(--lx-ink-muted);
		line-height: 1.45;
	}

	.lx-concept-chain {
		display: flex;
		align-items: stretch;
		gap: 0.5rem;
		overflow-x: auto;
		padding-top: 0.85rem;
		margin-top: 0.8rem;
		border-top: 1px dashed var(--lx-border);
	}

	.lx-chain-step {
		min-width: 10.5rem;
		flex: 1 0 10.5rem;
		padding: 0.62rem 0.78rem;
		border-radius: 0.55rem;
		border: 1px solid var(--lx-border);
		background: var(--card-bg);
		transition: border-color 120ms ease;
	}

	.lx-chain-step:hover {
		border-color: var(--lx-concept-border);
	}

	.lx-chain-meta {
		display: flex;
		align-items: center;
		gap: 0.35rem;
	}

	.lx-chain-book {
		font-size: 0.73rem;
		color: var(--lx-ink-faint);
	}

	.lx-chain-title {
		font-family: var(--lx-font-serif);
		font-weight: 700;
		font-size: 0.9rem;
		margin-top: 0.25rem;
		color: var(--lx-ink);
	}

	.lx-chain-arrow {
		align-self: center;
		color: var(--lx-concept);
		font-weight: 700;
		flex-shrink: 0;
	}
</style>
