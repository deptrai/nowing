"use client";

import { useTranslations } from "next-intl";

interface PublicChatSnapshotsEmptyStateProps {
	title?: string;
	description?: string;
}

export function PublicChatSnapshotsEmptyState({
	title,
	description,
}: PublicChatSnapshotsEmptyStateProps) {
	const t = useTranslations("publicChat");
	return (
		<div className="flex flex-col items-center justify-center py-12 text-center">
			<h3 className="text-sm md:text-base font-semibold mb-2">
				{title ?? t("empty_title")}
			</h3>
			<p className="text-[11px] md:text-xs text-muted-foreground max-w-sm">
				{description ?? t("empty_desc")}
			</p>
		</div>
	);
}
