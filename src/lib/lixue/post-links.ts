import { getCollection } from "astro:content";

export interface LinkedBlogPost {
	slug: string;
	href: string;
	title: string;
	description: string;
	category: string;
	published: Date;
	role: string;
	nodes: string[];
	concepts: string[];
	refs: string[];
}

let cachedPostsPromise: Promise<LinkedBlogPost[]> | null = null;

export async function getAllLinkedBlogPosts(): Promise<LinkedBlogPost[]> {
	if (!cachedPostsPromise) {
		cachedPostsPromise = getCollection("posts").then((entries) => {
			return entries
				.filter(
					(e) =>
						!e.data.draft &&
						e.data.lang !== "en" &&
						!e.id.endsWith(".en.md") &&
						Boolean(e.data.lixue),
				)
				.map((e) => ({
					slug: e.data.postSlug,
					href: `/posts/${e.data.postSlug}/`,
					title: e.data.title,
					description: e.data.description || "",
					category: e.data.category || "",
					published: e.data.published,
					role: e.data.lixue?.role || "",
					nodes: e.data.lixue?.nodes ?? [],
					concepts: e.data.lixue?.concepts ?? [],
					refs: e.data.lixue?.refs ?? [],
				}))
				.sort((a, b) => b.published.getTime() - a.published.getTime());
		});
	}
	return cachedPostsPromise;
}

export async function getBlogPostsForNode(
	nodeId: string,
): Promise<LinkedBlogPost[]> {
	const all = await getAllLinkedBlogPosts();
	return all.filter((p) => p.nodes.includes(nodeId));
}

export async function getBlogPostsForConcept(
	term: string,
): Promise<LinkedBlogPost[]> {
	const all = await getAllLinkedBlogPosts();
	return all.filter((p) => p.concepts.includes(term));
}
