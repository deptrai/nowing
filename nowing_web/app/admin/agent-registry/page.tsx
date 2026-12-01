"use client";

import { useAtom } from "jotai";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { currentUserAtom } from "@/atoms/user/user-query.atoms";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import {
	Dialog,
	DialogContent,
	DialogDescription,
	DialogFooter,
	DialogHeader,
	DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
	Select,
	SelectContent,
	SelectItem,
	SelectTrigger,
	SelectValue,
} from "@/components/ui/select";
import { Spinner } from "@/components/ui/spinner";
import { Switch } from "@/components/ui/switch";
import { Textarea } from "@/components/ui/textarea";
import type {
	AdminAgentConfigCreateRequest,
	AdminAgentConfigRead,
	AdminAgentConfigUpdateRequest,
} from "@/contracts/types/admin-agent-registry.types";
import { adminAgentRegistryApiService } from "@/lib/apis/admin-agent-registry-api.service";
import { cn } from "@/lib/utils";

const emptyDraft: AdminAgentConfigCreateRequest = {
	client_id: "",
	name: "",
	display_name: "",
	slug: "",
	system_instructions: "",
	enabled_tools: [],
	disabled_tools: [],
	model_name: "",
	citations_enabled: true,
	is_active: true,
};

function toolStringToArray(value: string): string[] {
	return value
		.split(",")
		.map((s) => s.trim())
		.filter(Boolean);
}

function toolArrayToString(value: string[]): string {
	return value.join(", ");
}

export default function AgentRegistryAdminPage() {
	const t = useTranslations("admin");
	const [{ data: user, isLoading: userLoading }] = useAtom(currentUserAtom);
	const [agents, setAgents] = useState<AdminAgentConfigRead[]>([]);
	const [loading, setLoading] = useState(false);
	const [filterClientId, setFilterClientId] = useState("");
	const [filterActive, setFilterActive] = useState<"all" | "active" | "inactive">("all");

	const [createOpen, setCreateOpen] = useState(false);
	const [editAgent, setEditAgent] = useState<AdminAgentConfigRead | null>(null);
	const [draft, setDraft] = useState<AdminAgentConfigCreateRequest & { id?: string }>(emptyDraft);
	const [isSubmitting, setIsSubmitting] = useState(false);

	const loadAgents = useCallback(
		async (clientId?: string) => {
			setLoading(true);
			try {
				const data = await adminAgentRegistryApiService.listAgents(clientId);
				setAgents(data);
			} catch (error) {
				toast.error(error instanceof Error ? error.message : t("agents_load_failed"));
			} finally {
				setLoading(false);
			}
		},
		[t]
	);

	useEffect(() => {
		if (user?.is_superuser) {
			void loadAgents();
		}
	}, [user, loadAgents]);

	const filteredAgents = useMemo(() => {
		return agents.filter((a) => {
			if (
				filterClientId.trim() &&
				!a.client_id.toLowerCase().includes(filterClientId.toLowerCase())
			) {
				return false;
			}
			if (filterActive === "active" && !a.is_active) {
				return false;
			}
			if (filterActive === "inactive" && a.is_active) {
				return false;
			}
			return true;
		});
	}, [agents, filterClientId, filterActive]);

	function openCreate() {
		setDraft(emptyDraft);
		setEditAgent(null);
		setCreateOpen(true);
	}

	function openEdit(agent: AdminAgentConfigRead) {
		setEditAgent(agent);
		setDraft({
			id: agent.id,
			client_id: agent.client_id,
			name: agent.name,
			display_name: agent.display_name,
			slug: agent.slug,
			system_instructions: agent.system_instructions ?? "",
			enabled_tools: agent.enabled_tools,
			disabled_tools: agent.disabled_tools,
			model_name: agent.model_name ?? "",
			citations_enabled: agent.citations_enabled,
			is_active: agent.is_active,
		});
		setCreateOpen(true);
	}

	function closeDialog() {
		setCreateOpen(false);
		setDraft(emptyDraft);
		setEditAgent(null);
	}

	async function handleSave() {
		if (!draft.client_id.trim() || !draft.name.trim() || !draft.display_name.trim()) {
			toast.error(t("agents_required_fields"));
			return;
		}

		const client_id = draft.client_id.trim();
		const basePayload = {
			name: draft.name.trim(),
			display_name: draft.display_name.trim(),
			slug: draft.slug.trim(),
			system_instructions: draft.system_instructions?.trim() || null,
			enabled_tools: draft.enabled_tools,
			disabled_tools: draft.disabled_tools,
			model_name: draft.model_name?.trim() || null,
			citations_enabled: draft.citations_enabled,
			is_active: draft.is_active,
		};
		const createPayload: AdminAgentConfigCreateRequest = {
			client_id,
			...basePayload,
		};

		setIsSubmitting(true);
		try {
			if (editAgent) {
				const update: AdminAgentConfigUpdateRequest = basePayload;
				await adminAgentRegistryApiService.updateAgent(editAgent.id, update);
				toast.success(t("agents_updated"));
			} else {
				await adminAgentRegistryApiService.createAgent(createPayload);
				toast.success(t("agents_created"));
			}
			closeDialog();
			await loadAgents(filterClientId || undefined);
		} catch (error) {
			toast.error(error instanceof Error ? error.message : t("agents_save_failed"));
		} finally {
			setIsSubmitting(false);
		}
	}

	async function handleDelete(agent: AdminAgentConfigRead) {
		if (!confirm(t("agents_confirm_deactivate", { name: agent.display_name }))) return;
		try {
			await adminAgentRegistryApiService.deleteAgent(agent.id);
			toast.success(t("agents_deactivated"));
			await loadAgents(filterClientId || undefined);
		} catch (error) {
			toast.error(error instanceof Error ? error.message : t("agents_deactivate_failed"));
		}
	}

	if (userLoading) {
		return (
			<div className="flex h-full items-center justify-center">
				<Spinner size="lg" />
			</div>
		);
	}

	if (!user?.is_superuser) {
		return (
			<div className="flex h-full flex-col items-center justify-center gap-4 p-6">
				<h1 className="text-2xl font-semibold">{t("agents_access_denied")}</h1>
				<p className="text-muted-foreground">{t("agents_access_denied_desc")}</p>
			</div>
		);
	}

	return (
		<div className="container mx-auto max-w-5xl p-6">
			<div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
				<div>
					<h1 className="font-serif text-2xl sm:text-3xl font-normal">{t("agents_title")}</h1>
					<p className="text-xs sm:text-sm text-muted-foreground font-sans">
						{t("agents_subtitle")}
					</p>
				</div>
				<div className="flex flex-wrap items-center gap-2">
					<Input
						placeholder={t("agents_filter_client")}
						value={filterClientId}
						onChange={(e) => setFilterClientId(e.target.value)}
						onKeyDown={(e) => {
							if (e.key === "Enter") {
								void loadAgents(filterClientId.trim() || undefined);
							}
						}}
						className="w-56"
					/>
					<Select
						value={filterActive}
						onValueChange={(val) => setFilterActive(val as "all" | "active" | "inactive")}
					>
						<SelectTrigger className="w-28">
							<SelectValue placeholder="Status" />
						</SelectTrigger>
						<SelectContent>
							<SelectItem value="all">{t("agents_filter_all")}</SelectItem>
							<SelectItem value="active">{t("agents_active")}</SelectItem>
							<SelectItem value="inactive">{t("agents_inactive")}</SelectItem>
						</SelectContent>
					</Select>
					<Button onClick={() => void loadAgents(filterClientId.trim() || undefined)}>
						{t("agents_refresh")}
					</Button>
					<Button onClick={openCreate}>{t("agents_add")}</Button>
				</div>
			</div>

			{loading ? (
				<div className="flex h-64 items-center justify-center">
					<Spinner size="lg" />
				</div>
			) : filteredAgents.length === 0 ? (
				<Card>
					<CardContent className="flex h-40 items-center justify-center text-muted-foreground">
						{t("agents_empty")}
					</CardContent>
				</Card>
			) : (
				<div className="grid gap-4 sm:grid-cols-2">
					{filteredAgents.map((agent) => (
						<Card key={agent.id}>
							<CardHeader>
								<div className="flex items-start justify-between">
									<div>
										<CardTitle>{agent.display_name}</CardTitle>
										<CardDescription>
											{agent.client_id} / {agent.slug}
										</CardDescription>
									</div>
									<div className="flex gap-1">
										{agent.is_active ? (
											<Badge variant="default">{t("agents_active")}</Badge>
										) : (
											<Badge variant="secondary">{t("agents_inactive")}</Badge>
										)}
										{agent.citations_enabled && (
											<Badge variant="outline">{t("agents_citations")}</Badge>
										)}
									</div>
								</div>
							</CardHeader>
							<CardContent className="space-y-2">
								<div className="text-sm text-muted-foreground">
									<span className="font-medium">{t("agents_name")}:</span> {agent.name}
								</div>
								{agent.model_name && (
									<div className="text-sm text-muted-foreground">
										<span className="font-medium">{t("agents_model")}:</span> {agent.model_name}
									</div>
								)}
								{agent.enabled_tools.length > 0 && (
									<div className="text-sm text-muted-foreground">
										<span className="font-medium">{t("agents_tools")}:</span>{" "}
										{agent.enabled_tools.join(", ")}
									</div>
								)}
								<div className="flex justify-end gap-2 pt-2">
									<Button variant="outline" size="sm" onClick={() => openEdit(agent)}>
										{t("agents_edit")}
									</Button>
									<Button variant="destructive" size="sm" onClick={() => void handleDelete(agent)}>
										{t("agents_deactivate")}
									</Button>
								</div>
							</CardContent>
						</Card>
					))}
				</div>
			)}

			<Dialog open={createOpen} onOpenChange={setCreateOpen}>
				<DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-2xl">
					<DialogHeader>
						<DialogTitle>{editAgent ? t("agents_edit_title") : t("agents_add_title")}</DialogTitle>
						<DialogDescription>
							{editAgent ? t("agents_edit_desc") : t("agents_create_desc")}
						</DialogDescription>
					</DialogHeader>

					<div className="grid gap-4 py-4 sm:grid-cols-2">
						<div className="space-y-2">
							<Label htmlFor="client_id">{t("agents_client_id")}</Label>
							<Input
								id="client_id"
								value={draft.client_id}
								disabled={!!editAgent}
								onChange={(e) =>
									setDraft((prev) => ({
										...prev,
										client_id: e.target.value,
									}))
								}
								placeholder="bdsai.vn"
							/>
						</div>

						<div className="space-y-2">
							<Label htmlFor="slug">{t("agents_slug")}</Label>
							<Input
								id="slug"
								value={draft.slug}
								onChange={(e) =>
									setDraft((prev) => ({
										...prev,
										slug: e.target.value,
									}))
								}
								placeholder="bdsai-listing-assistant"
							/>
						</div>

						<div className="space-y-2">
							<Label htmlFor="name">{t("agents_field_name")}</Label>
							<Input
								id="name"
								value={draft.name}
								onChange={(e) =>
									setDraft((prev) => ({
										...prev,
										name: e.target.value,
									}))
								}
							/>
						</div>

						<div className="space-y-2">
							<Label htmlFor="display_name">{t("agents_display_name")}</Label>
							<Input
								id="display_name"
								value={draft.display_name}
								onChange={(e) =>
									setDraft((prev) => ({
										...prev,
										display_name: e.target.value,
									}))
								}
							/>
						</div>

						<div className="space-y-2 sm:col-span-2">
							<div className="flex items-center justify-between">
								<Label htmlFor="system_instructions">{t("agents_system_instructions")}</Label>
								<span
									className={cn(
										"text-xs font-mono",
										(draft.system_instructions?.length ?? 0) > 8000
											? "text-destructive font-medium"
											: "text-muted-foreground"
									)}
								>
									{draft.system_instructions?.length ?? 0}/8000
								</span>
							</div>
							<Textarea
								id="system_instructions"
								value={draft.system_instructions ?? ""}
								onChange={(e) =>
									setDraft((prev) => ({
										...prev,
										system_instructions: e.target.value,
									}))
								}
								rows={4}
							/>
						</div>

						<div className="space-y-2">
							<Label htmlFor="enabled_tools">{t("agents_enabled_tools")}</Label>
							<Input
								id="enabled_tools"
								value={toolArrayToString(draft.enabled_tools)}
								onChange={(e) =>
									setDraft((prev) => ({
										...prev,
										enabled_tools: toolStringToArray(e.target.value),
									}))
								}
								placeholder="update_memory, create_automation"
							/>
						</div>

						<div className="space-y-2">
							<Label htmlFor="disabled_tools">{t("agents_disabled_tools")}</Label>
							<Input
								id="disabled_tools"
								value={toolArrayToString(draft.disabled_tools)}
								onChange={(e) =>
									setDraft((prev) => ({
										...prev,
										disabled_tools: toolStringToArray(e.target.value),
									}))
								}
							/>
						</div>

						<div className="space-y-2">
							<Label htmlFor="model_name">{t("agents_model_name")}</Label>
							<Input
								id="model_name"
								value={draft.model_name ?? ""}
								onChange={(e) =>
									setDraft((prev) => ({
										...prev,
										model_name: e.target.value,
									}))
								}
								placeholder="gpt-4o"
							/>
						</div>

						<div className="flex items-center gap-4 pt-2">
							<div className="flex items-center gap-2">
								<Switch
									id="citations_enabled"
									checked={draft.citations_enabled}
									onCheckedChange={(checked) =>
										setDraft((prev) => ({ ...prev, citations_enabled: checked }))
									}
								/>
								<Label htmlFor="citations_enabled" className="cursor-pointer">
									{t("agents_citations")}
								</Label>
							</div>

							<div className="flex items-center gap-2">
								<Switch
									id="is_active"
									checked={draft.is_active}
									onCheckedChange={(checked) =>
										setDraft((prev) => ({ ...prev, is_active: checked }))
									}
								/>
								<Label htmlFor="is_active" className="cursor-pointer">
									{t("agents_active")}
								</Label>
							</div>
						</div>
					</div>

					<DialogFooter>
						<Button variant="outline" onClick={closeDialog} disabled={isSubmitting}>
							{t("agents_cancel")}
						</Button>
						<Button onClick={() => void handleSave()} disabled={isSubmitting}>
							{isSubmitting
								? t("agents_saving")
								: editAgent
									? t("agents_save_changes")
									: t("agents_create")}
						</Button>
					</DialogFooter>
				</DialogContent>
			</Dialog>
		</div>
	);
}
