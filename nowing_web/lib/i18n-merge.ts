/**
 * Deep-merge locale messages on top of the English bundle.
 *
 * Partial locales (es/pt/hi/zh/ko) ship incomplete coverage — merging them over
 * English makes untranslated keys fall back instead of rendering raw
 * `section.key` strings through next-intl's MISSING_MESSAGE fallback.
 */
export type Messages = Record<string, unknown>;

export function deepMergeMessages(base: Messages, override: Messages): Messages {
	const out: Messages = { ...base };
	for (const [key, value] of Object.entries(override)) {
		const current = out[key];
		out[key] =
			value !== null &&
			typeof value === "object" &&
			!Array.isArray(value) &&
			current !== null &&
			typeof current === "object" &&
			!Array.isArray(current)
				? deepMergeMessages(current as Messages, value as Messages)
				: value;
	}
	return out;
}
