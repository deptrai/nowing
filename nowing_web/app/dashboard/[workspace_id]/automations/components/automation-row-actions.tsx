"use client";
import { useAtomValue } from "jotai";
import { MoreHorizontal, Pause, Play, Trash2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { useState } from "react";
import { updateAutomationMutationAtom } from "@/atoms/automations/automations-mutation.atoms";
import { Button } from "@/components/ui/button";
import {
	DropdownMenu,
	DropdownMenuContent,
	DropdownMenuItem,
	DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import type { AutomationSummary } from "@/contracts/types/automation.types";
import { DeleteAutomationDialog } from "./delete-automation-dialog";

interface AutomationRowActionsProps {
	automation: AutomationSummary;
	workspaceId: number;
	canUpdate: boolean;
	canDelete: boolean;
}

/**
 * Three-dot menu on each row: pause/resume (if updatable) and delete
 * (if deletable). The menu itself is hidden when the user has neither
 * permission so we don't render an empty trigger.
 */
export function AutomationRowActions({
	automation,
	workspaceId,
	canUpdate,
	canDelete,
}: AutomationRowActionsProps) {
	const t = useTranslations("automations");
	const { mutateAsync: updateAutomation, isPending: updating } = useAtomValue(
		updateAutomationMutationAtom
	);
	const [deleteOpen, setDeleteOpen] = useState(false);

	if (!canUpdate && !canDelete) return null;

	const nextStatus = automation.status === "active" ? "paused" : "active";
	const pauseLabel = automation.status === "active" ? t("auto_pause") : t("auto_resume");
	const PauseIcon = automation.status === "active" ? Pause : Play;
	const canToggle = canUpdate && automation.status !== "archived";

	async function handleTogglePause() {
		await updateAutomation({
			automationId: automation.id,
			patch: { status: nextStatus },
		});
	}

	return (
		<>
			<DropdownMenu>
				<DropdownMenuTrigger asChild>
					<Button
						variant="ghost"
						size="icon"
						className="h-6 w-6 hover:bg-transparent"
						aria-label={t("actions_for", { name: automation.name })}
					>
						<MoreHorizontal className="h-3.5 w-3.5 text-muted-foreground" aria-hidden="true" />
					</Button>
				</DropdownMenuTrigger>
				<DropdownMenuContent align="end" className="w-32 z-80">
					{canToggle && (
						<DropdownMenuItem onSelect={handleTogglePause} disabled={updating}>
							<PauseIcon className="mr-2 h-4 w-4" aria-hidden="true" />
							{pauseLabel}
						</DropdownMenuItem>
					)}
					{canDelete && (
						<DropdownMenuItem onSelect={() => setDeleteOpen(true)}>
							<Trash2 className="mr-2 h-4 w-4" aria-hidden="true" />
							{t("auto_delete")}
						</DropdownMenuItem>
					)}
				</DropdownMenuContent>
			</DropdownMenu>

			{canDelete && (
				<DeleteAutomationDialog
					open={deleteOpen}
					onOpenChange={setDeleteOpen}
					automationId={automation.id}
					automationName={automation.name}
					workspaceId={workspaceId}
				/>
			)}
		</>
	);
}
