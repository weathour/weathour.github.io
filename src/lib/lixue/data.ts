import fs from "node:fs";
import path from "node:path";
import type {
	BacklinkItem,
	BookCatalogEntry,
	BookFull,
	ComparisonsData,
	ConceptsData,
	DocsData,
	GlobalNodeMeta,
	LixueManifest,
	SourcesData,
	TopologyData,
} from "./types";

const DATA_ROOT = path.resolve(process.cwd(), "src/data/lixue");

const jsonCache = new Map<string, unknown>();

function readJson<T>(relPath: string): T {
	const cached = jsonCache.get(relPath);
	if (cached !== undefined) {
		return cached as T;
	}
	const raw = fs.readFileSync(path.join(DATA_ROOT, relPath), "utf-8");
	const parsed = JSON.parse(raw) as T;
	jsonCache.set(relPath, parsed);
	return parsed;
}

export function getManifest(): LixueManifest {
	return readJson<LixueManifest>("manifest.json");
}

export function getBooksCatalog(): BookCatalogEntry[] {
	return readJson<BookCatalogEntry[]>("books.json");
}

export function getActiveBooksCatalog(): BookCatalogEntry[] {
	return getBooksCatalog().filter((b) => b.status === "active");
}

export function getBookFull(slug: string): BookFull {
	return readJson<BookFull>(`books/${slug}.json`);
}

export function getTopology(): TopologyData {
	return readJson<TopologyData>("topology.json");
}

export function getConcepts(): ConceptsData {
	return readJson<ConceptsData>("concepts.json");
}

export function getSources(): SourcesData {
	return readJson<SourcesData>("sources.json");
}

export function getComparisons(): ComparisonsData {
	return readJson<ComparisonsData>("comparisons.json");
}

export function getDocs(): DocsData {
	return readJson<DocsData>("docs.json");
}

export function getBacklinks(): Record<string, BacklinkItem[]> {
	return readJson<Record<string, BacklinkItem[]>>("backlinks.json");
}

let nodeMetaCache: Map<string, GlobalNodeMeta> | null = null;

export function getGlobalNodeMap(): Map<string, GlobalNodeMeta> {
	if (nodeMetaCache) return nodeMetaCache;
	const map = new Map<string, GlobalNodeMeta>();
	for (const b of getActiveBooksCatalog()) {
		const full = getBookFull(b.slug);
		for (const r of full.resultsIndex) {
			map.set(r.globalId, {
				globalId: r.globalId,
				code: full.code,
				id: r.id,
				bookSlug: full.slug,
				bookTitle: full.title,
				kind: r.kind,
				group: r.group,
				title: r.title,
				plain: r.plain,
				href: `/lixue/t/${full.slug}/${String(r.chapter).padStart(2, "0")}/#r${r.id}`,
			});
		}
	}
	const docs = getDocs();
	for (const jdoc of docs.jointTexDocs) {
		for (const cl of jdoc.claimsIndex) {
			map.set(cl.globalId, {
				globalId: cl.globalId,
				code: jdoc.code,
				id: cl.id,
				bookSlug: jdoc.slug,
				bookTitle: jdoc.title,
				kind: cl.kind,
				group: cl.group,
				title: cl.title,
				plain: cl.plain,
				href: `/lixue/doc/${jdoc.slug}/#r${cl.id}`,
			});
		}
	}
	nodeMetaCache = map;
	return map;
}

export function resolveGlobalRef(globalId: string): GlobalNodeMeta | undefined {
	return getGlobalNodeMap().get(globalId);
}

export function formatGlobalRefLabel(globalId: string): string {
	const meta = resolveGlobalRef(globalId);
	if (!meta) return globalId.replace(":", " ");
	if (meta.code === "合" || meta.code === "学") {
		return meta.id;
	}
	return `${meta.code} ${meta.id}`;
}

export const EPISTEMIC_META: Record<
	string,
	{
		label: string;
		note: string;
		tone: "accent" | "concept" | "method" | "revise" | "muted";
	}
> = {
	foundation: {
		label: "体系总纲",
		note: "立学工程的核心总纲、基本立场与全图纲领。",
		tone: "accent",
	},
	method: {
		label: "立学方法",
		note: "著作体例、原理本取法与阅读次序说明。",
		tone: "method",
	},
	synthesis: {
		label: "跨支合论",
		note: "综合多卷已证主张与原典取法的专题合论。",
		tone: "concept",
	},
	audit: {
		label: "回审与互校",
		note: "跨卷反例检验、改判记录与成书自我批判。",
		tone: "revise",
	},
	open: {
		label: "开放前沿",
		note: "待继续检验与开展的开放研究问题清单。",
		tone: "method",
	},
	"discussion-draft": {
		label: "公开讨论底稿",
		note: "本篇为阶段性讨论存本或分工提案，记录开放理论争点与备选路径，不代表已定公理；正式立论以各卷正文为准。",
		tone: "revise",
	},
};
