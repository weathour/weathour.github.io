export type LixueResultGroup =
	| "foundation"
	| "claim"
	| "method"
	| "prohibition";

export type LixueEpistemicStatus =
	| "foundation"
	| "method"
	| "synthesis"
	| "audit"
	| "open"
	| "discussion-draft";

export interface BookCatalogEntry {
	slug: string;
	code: string;
	roman: string;
	title: string;
	subtitle: string;
	departmentId: string;
	department: string;
	seriesId: string;
	series: string;
	question: string;
	status: "active" | "frozen";
	layer: number;
	order: number;
	introChapters?: number;
	stats?: {
		chapters: number;
		results: number;
		tasks: number;
		syntheses: number;
		terms: number;
		sources: number;
	};
}

export interface OutlineSubidea {
	target: string;
	globalId: string | null;
	chapter: number | null;
	href: string;
	text: string;
}

export interface OutlineItem {
	roman: string;
	target: string;
	chapter: number | null;
	href: string;
	text: string;
	theme: string;
	subideas: OutlineSubidea[];
}

export interface PartChapterRef {
	number: number;
	label: string;
	title: string;
	resultCount: number;
}

export interface BookPart {
	title: string;
	startChapter: number;
	endChapter: number;
	chapters: PartChapterRef[];
}

export interface ParagraphBlock {
	type: "paragraph";
	html: string;
	refs: string[];
	sources?: string[];
	terms?: string[];
}

export interface ResultBlock {
	type: "result";
	id: string;
	globalId: string;
	kind: string;
	group: LixueResultGroup;
	groupLabel: string;
	title: string;
	html: string;
	plain: string;
	proofHtml: string | null;
	refs: string[];
	sources: string[];
	terms: string[];
	related: string[];
	isIntro?: boolean;
}

export interface TableBlock {
	type: "table";
	headers: string[];
	rows: string[][];
}

export interface DiagramBlock {
	type: "diagram";
	id: string;
	anchorId?: string;
	caption: string;
	captionHtml?: string;
	svg: string;
}

export type ChapterBlock =
	| ParagraphBlock
	| ResultBlock
	| TableBlock
	| DiagramBlock;

export interface ChapterSection {
	id: string;
	number: number | null;
	title: string;
	blocks: ChapterBlock[];
}

export interface BookChapter {
	number: number;
	label: string;
	title: string;
	part: string;
	isPartStart: boolean;
	isIntro: boolean;
	resultCount: number;
	sections: ChapterSection[];
}

export interface BookTask {
	question: string;
	targets: string[];
}

export interface BookSynthesis {
	title: string;
	summary: string;
	targets: string[];
}

export interface BibEntry {
	key: string;
	work: string;
	note: string;
	url: string;
	internalSlug?: string;
}

export interface ResultIndexEntry {
	id: string;
	globalId: string;
	chapter: number;
	kind: string;
	group: LixueResultGroup;
	title: string;
	plain: string;
	refs: string[];
	related: string[];
}

export interface BookFull extends BookCatalogEntry {
	status: "active";
	introChapters: number;
	stats: {
		chapters: number;
		results: number;
		tasks: number;
		syntheses: number;
		terms: number;
		sources: number;
	};
	parts: BookPart[];
	outline: OutlineItem[];
	tasks: BookTask[];
	syntheses: BookSynthesis[];
	bibliography: BibEntry[];
	chapters: BookChapter[];
	resultsIndex: ResultIndexEntry[];
	termOccurrences: Array<{
		term: string;
		globalId: string;
		chapter: number;
		kind: string;
		title: string;
		plain: string;
	}>;
	sourceOccurrences: Record<string, string[]>;
}

export interface TopologyNode {
	id: string;
	label: string;
	short: string;
	code: string;
	layer: number;
	kind:
		| "root"
		| "root-book"
		| "discipline-book"
		| "frozen-book"
		| "synthesis"
		| "reserved";
	status: "active" | "frozen" | "reserved";
	x: number;
	y: number;
	href: string;
	question: string;
}

export interface TopologyEdge {
	from: string;
	to: string;
	type: "derive" | "concept" | "revise";
	label: string;
	weight?: number;
	concepts?: string[];
}

export interface SpecializedFieldFoundation {
	name: string;
	established: string;
	refs: Array<{ label: string; globalId: string }>;
	openProblem: string;
}

export interface ReservedDivision {
	id: string;
	title: string;
	status: "reserved";
	layer: number;
	question: string;
	subfields: Array<{
		name: string;
		question: string;
		connects: string;
	}>;
	upstreamRoots: string[];
	foundations: SpecializedFieldFoundation[];
	bridgeConcepts: string[];
	featuredQuestion?: string;
}

export interface BuiltDivisionExtension {
	division: string;
	activeSeries: string;
	foundations: SpecializedFieldFoundation[];
	reservedDirections: Array<{
		name: string;
		question: string;
	}>;
}

export interface TopologyData {
	viewBox: { width: number; height: number };
	layers: Array<{ id: number; title: string; subtitle: string }>;
	nodes: TopologyNode[];
	edges: TopologyEdge[];
	reservedDivisions: ReservedDivision[];
	builtDivisionExtensions: BuiltDivisionExtension[];
}

export interface ConceptBookAppearance {
	bookSlug: string;
	bookCode: string;
	bookRoman: string;
	bookTitle: string;
	series: string;
	layer: number;
	primaryId: string;
	primaryKind: string;
	primaryTitle: string;
	primaryPlain: string;
	href: string;
	occurrences: Array<{
		globalId: string;
		chapter: number;
		kind: string;
		title: string;
	}>;
}

export interface ConceptEntry {
	term: string;
	bookCount: number;
	occurrenceCount: number;
	isShared: boolean;
	books: ConceptBookAppearance[];
}

export interface ConceptsData {
	shared: ConceptEntry[];
	all: ConceptEntry[];
}

export interface SourceCitation {
	bookSlug: string;
	bookCode: string;
	bookTitle: string;
	key: string;
	note: string;
	url: string;
	places: string[];
}

export interface PrimaryWorkEntry {
	work: string;
	author: string;
	citations: SourceCitation[];
}

export interface ThinkerSummary {
	author: string;
	workCount: number;
	citationCount: number;
	works: string[];
}

export interface InternalCrossCitation {
	from: string;
	to: string;
	key: string;
	note: string;
}

export interface SourcesData {
	works: PrimaryWorkEntry[];
	thinkers: ThinkerSummary[];
	internalCrossCitations: InternalCrossCitation[];
}

export interface RefBadge {
	label: string;
	globalId: string;
}

export interface SixBookQuestion {
	number: number;
	group: string;
	title: string;
	summary: string;
	leftRefs: RefBadge[];
	rightRefs: RefBadge[];
}

export interface TwelveCorrespondence {
	number: number;
	title: string;
	refs: RefBadge[];
	transferable: string;
	breakingCondition: string;
}

export interface ThirtyTwoJointQuestion {
	number: number;
	title: string;
	summary: string;
	refs: RefBadge[];
}

export interface ComparisonsData {
	sixBookQuestions: SixBookQuestion[];
	twelveCorrespondences: TwelveCorrespondence[];
	eightFields: SpecializedFieldFoundation[];
	thirtyTwoJoint: ThirtyTwoJointQuestion[];
}

export interface MarkdownPublicDoc {
	slug: string;
	title: string;
	group: string;
	epistemicStatus: LixueEpistemicStatus;
	markdown: string;
	refs: string[];
}

export interface JointTexDoc {
	slug: string;
	code: string;
	title: string;
	subtitle: string;
	epistemicStatus: LixueEpistemicStatus;
	claimCount: number;
	sections: Array<{
		id: string;
		title: string;
		blocks: Array<ParagraphBlock | ResultBlock | TableBlock>;
	}>;
	claimsIndex: Array<{
		id: string;
		globalId: string;
		kind: string;
		group: LixueResultGroup;
		title: string;
		plain: string;
		refs: string[];
	}>;
}

export interface DocsData {
	markdownDocs: MarkdownPublicDoc[];
	jointTexDocs: JointTexDoc[];
}

export interface BacklinkItem {
	from: string;
	label: string;
	href: string;
	rel: "deduce" | "related" | "cross" | "doc";
}

export interface LixueManifest {
	schemaVersion: number;
	activeBooks: number;
	frozenBooks: number;
	chapters: number;
	results: number;
	jointClaims: number;
	tasks: number;
	syntheses: number;
	uniqueTerms: number;
	sharedConcepts: number;
	uniqueWorks: number;
	internalCrossCitations: number;
	backlinkTargets: number;
	topologyNodes: number;
	topologyEdges: number;
	mathExpressions: number;
	publicDocs: number;
}

export interface GlobalNodeMeta {
	globalId: string;
	code: string;
	id: string;
	bookSlug: string;
	bookTitle: string;
	kind: string;
	group: LixueResultGroup;
	title: string;
	plain: string;
	href: string;
}
