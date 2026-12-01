"use client";

import { useQuery } from "@tanstack/react-query";
import { useAtomValue } from "jotai";
import {
	AlertTriangle,
	BarChart3,
	Bot,
	ChevronRight,
	Copy,
	CreditCard,
	Earth,
	FileText,
	Image,
	Logs,
	type LucideIcon,
	MessageCircleReply,
	MessageSquare,
	Mic,
	MoreHorizontal,
	Pencil,
	ScanEye,
	Settings,
	Shield,
	SlidersHorizontal,
	Trash2,
	Unplug,
	Users,
	Video,
	Workflow,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { canPerform, myAccessAtom } from "@/atoms/members/members-query.atoms";
import { permissionsAtom } from "@/atoms/permissions/permissions-query.atoms";
import {
	createRoleMutationAtom,
	deleteRoleMutationAtom,
	updateRoleMutationAtom,
} from "@/atoms/roles/roles-mutation.atoms";
import {
	AlertDialog,
	AlertDialogAction,
	AlertDialogCancel,
	AlertDialogContent,
	AlertDialogDescription,
	AlertDialogFooter,
	AlertDialogHeader,
	AlertDialogTitle,
	AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import {
	Dialog,
	DialogContent,
	DialogDescription,
	DialogHeader,
	DialogTitle,
} from "@/components/ui/dialog";
import {
	DropdownMenu,
	DropdownMenuContent,
	DropdownMenuItem,
	DropdownMenuSeparator,
	DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Spinner } from "@/components/ui/spinner";
import type { PermissionInfo } from "@/contracts/types/permissions.types";
import type {
	CreateRoleRequest,
	DeleteRoleRequest,
	Role,
	UpdateRoleRequest,
} from "@/contracts/types/roles.types";
import { rolesApiService } from "@/lib/apis/roles-api.service";
import { cacheKeys } from "@/lib/query-client/cache-keys";
import { cn } from "@/lib/utils";

const getCategoryConfig = (
	t: (k: string) => string
): Record<string, { label: string; icon: LucideIcon; description: string; order: number }> => ({
	documents: {
		label: "Documents",
		icon: FileText,
		description: t("f_manage_files_notes_and"),
		order: 1,
	},
	analytics: {
		label: "Analytics",
		icon: BarChart3,
		description: t("f_view_workspace_analytics_adoption"),
		order: 1.5,
	},
	chats: {
		label: "AI Chats",
		icon: MessageSquare,
		description: t("roles_chats_desc"),
		order: 2,
	},
	comments: {
		label: "Comments",
		icon: MessageCircleReply,
		description: t("roles_comments_desc"),
		order: 3,
	},
	llm_configs: {
		label: "AI Models",
		icon: Bot,
		description: t("roles_ai_models_desc"),
		order: 4,
	},
	image_generations: {
		label: "Image Models",
		icon: Image,
		description: t("roles_perm_image_desc"),
		order: 4.1,
	},
	vision_configs: {
		label: "Vision Models",
		icon: ScanEye,
		description: t("roles_vision_models_desc"),
		order: 4.2,
	},
	video_presentations: {
		label: "Video Presentations",
		icon: Video,
		description: t("roles_perm_video_desc"),
		order: 4.3,
	},
	podcasts: {
		label: t("x_podcasts"),
		icon: Mic,
		description: t("roles_podcasts_desc"),
		order: 5,
	},
	automations: {
		label: t("x_automations"),
		icon: Workflow,
		description: t("roles_automations_desc"),
		order: 5.5,
	},
	connectors: {
		label: "Connectors",
		icon: Unplug,
		description: t("roles_connectors_desc"),
		order: 6,
	},
	source: {
		label: "Sources & Connectors",
		icon: Unplug,
		description: t("roles_scrapers_desc"),
		order: 6.1,
	},
	tools: {
		label: "Agent Tools",
		icon: Bot,
		description: t("roles_mcp_tools_desc"),
		order: 6.2,
	},
	logs: {
		label: "Activity Logs",
		icon: Logs,
		description: t("roles_perm_audit_desc"),
		order: 7,
	},
	memory: {
		label: "Memory",
		icon: Shield,
		description: t("roles_memory_desc"),
		order: 7.5,
	},
	members: {
		label: "Team Members",
		icon: Users,
		description: t("roles_team_desc"),
		order: 8,
	},
	roles: {
		label: "Roles",
		icon: Shield,
		description: t("roles_permissions_desc"),
		order: 9,
	},
	settings: {
		label: "Settings",
		icon: Settings,
		description: t("roles_workspace_settings_desc"),
		order: 10,
	},
	billing: {
		label: "Billing",
		icon: CreditCard,
		description: t("roles_billing_desc"),
		order: 10.5,
	},
	public_sharing: {
		label: "Public Chat Sharing",
		icon: Earth,
		description: t("roles_perm_share_desc"),
		order: 11,
	},
	general: {
		label: "General",
		icon: SlidersHorizontal,
		description: t("roles_general_desc"),
		order: 12,
	},
});

// System role descriptions arrive from the backend in English; map known
// system roles to localized strings, custom roles keep their own description.
const SYSTEM_ROLE_DESC_KEYS: Record<string, string> = {
	owner: "roles_sys_owner_desc",
	editor: "roles_sys_editor_desc",
	viewer: "roles_sys_viewer_desc",
};

const ACTION_LABELS: Record<string, string> = {
	create: "Create",
	read: "Read",
	update: "Update",
	delete: "Delete",
	invite: "Invite",
	view: "View",
	remove: "Remove",
	manage_roles: "Manage Roles",
	manage: "Manage",
	configure: "Configure",
	enable: "Enable",
	execute: "Execute",
};

export const getRolePresets = (t: (k: string) => string) => ({
	viewer: {
		name: t("roles_preset_viewer_name"),
		label: t("roles_preset_viewer_label"),
		description: t("roles_viewer_desc"),
		permissions: [
			"documents:read",
			"chats:read",
			"comments:create",
			"comments:read",
			"llm_configs:read",
			"podcasts:read",
			"automations:read",
			"connectors:read",
			"logs:read",
			"members:view",
			"roles:read",
			"settings:view",
			"memory:read",
		],
	},
	editor: {
		name: t("roles_preset_editor_name"),
		label: t("roles_preset_editor_label"),
		description: t("roles_editor_desc"),
		permissions: [
			"documents:read",
			"chats:read",
			"comments:create",
			"comments:read",
			"llm_configs:read",
			"podcasts:read",
			"automations:read",
			"connectors:read",
			"logs:read",
			"members:view",
			"roles:read",
			"settings:view",
			"memory:read",
			"documents:create",
			"documents:update",
			"chats:create",
			"chats:update",
			"automations:create",
			"automations:update",
			"automations:execute",
			"connectors:create",
			"connectors:update",
			"members:invite",
			"memory:create",
			"memory:update",
			"tools:enable",
			"source:configure",
		],
	},
	analyst: {
		name: t("roles_preset_analyst_name"),
		label: t("roles_preset_analyst_label"),
		description: t("roles_researcher_desc"),
		permissions: [
			"documents:read",
			"chats:read",
			"logs:read",
			"members:view",
			"memory:read",
			"analytics:read",
		],
	},
	billing: {
		name: t("roles_preset_billing_name"),
		label: t("roles_preset_billing_label"),
		description: t("roles_billing_admin_desc"),
		permissions: ["settings:view", "members:view", "billing:read", "billing:manage"],
	},
	custom: {
		name: t("roles_preset_custom_name"),
		label: t("roles_preset_custom_label"),
		description: t("roles_custom_desc"),
		permissions: [] as string[],
	},
});

export const ROLE_TEMPLATES = getRolePresets((k) => k);
export const ROLE_PRESETS = ROLE_TEMPLATES;

type PermissionWithDescription = PermissionInfo;

// ============ Roles Manager (for Settings page) ============

export function RolesManager({ workspaceId }: { workspaceId: number }) {
	const { data: access = null } = useAtomValue(myAccessAtom);

	const hasPermission = useCallback(
		(permission: string) => canPerform(access, permission),
		[access]
	);

	const { data: roles = [], isLoading: rolesLoading } = useQuery({
		queryKey: cacheKeys.roles.all(workspaceId.toString()),
		queryFn: () => rolesApiService.getRoles({ workspace_id: workspaceId }),
		enabled: !!workspaceId,
	});

	const { data: permissionsData } = useAtomValue(permissionsAtom);
	const permissions = permissionsData?.permissions || [];
	const groupedPermissions = useMemo(() => {
		const groups: Record<string, typeof permissions> = {};
		for (const perm of permissions) {
			if (!groups[perm.category]) {
				groups[perm.category] = [];
			}
			groups[perm.category].push(perm);
		}
		return groups;
	}, [permissions]);

	const { mutateAsync: createRole } = useAtomValue(createRoleMutationAtom);
	const { mutateAsync: updateRole } = useAtomValue(updateRoleMutationAtom);
	const { mutateAsync: deleteRole } = useAtomValue(deleteRoleMutationAtom);

	const handleUpdateRole = useCallback(
		async (
			roleId: number,
			data: {
				name?: string;
				description?: string | null;
				permissions?: string[];
				is_default?: boolean;
			}
		): Promise<Role> => {
			const request: UpdateRoleRequest = {
				workspace_id: workspaceId,
				role_id: roleId,
				data: data,
			};
			return await updateRole(request);
		},
		[updateRole, workspaceId]
	);

	const handleDeleteRole = useCallback(
		async (roleId: number): Promise<boolean> => {
			const request: DeleteRoleRequest = {
				workspace_id: workspaceId,
				role_id: roleId,
			};
			await deleteRole(request);
			return true;
		},
		[deleteRole, workspaceId]
	);

	const handleCreateRole = useCallback(
		async (roleData: CreateRoleRequest["data"]): Promise<Role> => {
			const request: CreateRoleRequest = {
				workspace_id: workspaceId,
				data: roleData,
			};
			return await createRole(request);
		},
		[createRole, workspaceId]
	);

	return (
		<RolesContent
			roles={roles}
			groupedPermissions={groupedPermissions}
			loading={rolesLoading}
			onUpdateRole={handleUpdateRole}
			onDeleteRole={handleDeleteRole}
			onCreateRole={handleCreateRole}
			canUpdate={hasPermission("roles:update")}
			canDelete={hasPermission("roles:delete")}
			canCreate={hasPermission("roles:create")}
		/>
	);
}

function PermissionsBadge({ permissions }: { permissions: string[] }) {
	const t = useTranslations("settings");
	if (permissions.includes("*")) {
		return (
			<div className="rounded-md border-0 bg-muted px-1.5 py-0.5 text-muted-foreground">
				<span className="text-[10px] font-medium whitespace-nowrap">{t("roles_full_access")}</span>
			</div>
		);
	}
	return (
		<div className="rounded-md border-0 bg-muted px-1.5 py-0.5 text-muted-foreground">
			<span className="text-[10px] font-medium whitespace-nowrap">
				{t("roles_permissions_count", { count: permissions.length })}
			</span>
		</div>
	);
}

// ============ Roles Content ============

function RolesContent({
	roles,
	groupedPermissions,
	loading,
	onUpdateRole,
	onDeleteRole,
	onCreateRole,
	canUpdate,
	canDelete,
	canCreate,
}: {
	roles: Role[];
	groupedPermissions: Record<string, PermissionWithDescription[]>;
	loading: boolean;
	onUpdateRole: (
		roleId: number,
		data: {
			name?: string;
			description?: string | null;
			permissions?: string[];
			is_default?: boolean;
		}
	) => Promise<Role>;
	onDeleteRole: (roleId: number) => Promise<boolean>;
	onCreateRole: (data: CreateRoleRequest["data"]) => Promise<Role>;
	canUpdate: boolean;
	canDelete: boolean;
	canCreate: boolean;
}) {
	const t = useTranslations("settings");
	const [showCreateRole, setShowCreateRole] = useState(false);
	const [cloningRole, setCloningRole] = useState<Role | null>(null);
	const [editingRoleId, setEditingRoleId] = useState<number | null>(null);
	const [expandedRoleId, setExpandedRoleId] = useState<number | null>(null);

	if (loading) {
		return (
			<div className="flex items-center justify-center py-12">
				<Spinner size="md" className="text-primary" />
			</div>
		);
	}

	const editingRole = editingRoleId !== null ? roles.find((r) => r.id === editingRoleId) : null;

	const handleOpenCreate = () => {
		setCloningRole(null);
		setShowCreateRole(true);
	};

	const handleCloneRole = (role: Role) => {
		setCloningRole(role);
		setShowCreateRole(true);
	};

	return (
		<div className="space-y-6">
			{canCreate && (
				<div className="flex justify-end">
					<Button
						variant="outline"
						onClick={handleOpenCreate}
						className="gap-2 bg-white text-black hover:bg-accent hover:text-accent-foreground dark:bg-white dark:text-black"
					>
						{t("roles_create_custom_btn")}
					</Button>
				</div>
			)}

			<CreateRoleDialog
				open={showCreateRole}
				onOpenChange={(open) => {
					setShowCreateRole(open);
					if (!open) setCloningRole(null);
				}}
				groupedPermissions={groupedPermissions}
				onCreateRole={onCreateRole}
				cloneRole={cloningRole}
			/>

			{editingRole && (
				<EditRoleDialog
					open={!!editingRole}
					onOpenChange={(open) => {
						if (!open) setEditingRoleId(null);
					}}
					role={editingRole}
					groupedPermissions={groupedPermissions}
					onUpdateRole={onUpdateRole}
				/>
			)}

			<div className="space-y-3">
				{roles.map((role) => {
					const isExpanded = expandedRoleId === role.id;
					const isFullAccess = role.permissions.includes("*");

					const grouped: Record<string, string[]> = {};
					if (!isFullAccess) {
						for (const perm of role.permissions) {
							const [category, action] = perm.split(":");
							if (!grouped[category]) grouped[category] = [];
							grouped[category].push(action);
						}
					}
					const sortedCategories = Object.keys(grouped).sort((a, b) => {
						const orderA = getCategoryConfig(t)[a]?.order ?? 99;
						const orderB = getCategoryConfig(t)[b]?.order ?? 99;
						return orderA - orderB;
					});

					return (
						<div key={role.id} className="rounded-lg border border-border/60 overflow-hidden">
							<div className="group/role-header flex items-center gap-4 p-4 transition-colors hover:bg-accent hover:text-accent-foreground focus-within:bg-accent focus-within:text-accent-foreground">
								<Button
									type="button"
									variant="ghost"
									aria-expanded={isExpanded}
									className="h-auto min-w-0 flex-1 justify-start gap-4 p-0 text-left font-normal hover:bg-transparent hover:text-inherit focus-visible:ring-0"
									onClick={() => setExpandedRoleId(isExpanded ? null : role.id)}
								>
									<div className="flex-1 min-w-0 text-left">
										<div className="flex items-center gap-2">
											<span className="font-medium text-sm">{role.name}</span>
											{role.is_system_role && (
												<span className="text-[10px] px-1.5 py-0.5 rounded bg-muted text-muted-foreground font-medium">
													{t("roles_system_badge")}
												</span>
											)}
											{role.is_default && (
												<span className="text-[10px] px-1.5 py-0.5 rounded bg-muted text-muted-foreground font-medium">
													{t("roles_default_badge")}
												</span>
											)}
										</div>
										{role.description && (
											<p className="text-xs text-muted-foreground mt-0.5 truncate">
												{role.is_system_role &&
												SYSTEM_ROLE_DESC_KEYS[role.name?.toLowerCase()]
													? t(SYSTEM_ROLE_DESC_KEYS[role.name.toLowerCase()])
													: role.description}
											</p>
										)}
									</div>

									<div className="shrink-0">
										<PermissionsBadge permissions={role.permissions} />
									</div>
								</Button>

								{!role.is_system_role && (
									<div className="shrink-0">
										<DropdownMenu>
											<DropdownMenuTrigger asChild>
												<Button variant="ghost" size="icon" className="h-8 w-8">
													<MoreHorizontal className="h-4 w-4" aria-hidden="true" />
												</Button>
											</DropdownMenuTrigger>
											<DropdownMenuContent align="end" onCloseAutoFocus={(e) => e.preventDefault()}>
												{canCreate && (
													<DropdownMenuItem
														data-testid={`clone-role-${role.id}`}
														onClick={() => handleCloneRole(role)}
													>
														<Copy className="h-4 w-4 mr-2" aria-hidden="true" />
														{t("roles_clone_role")}
													</DropdownMenuItem>
												)}
												{canUpdate && (
													<DropdownMenuItem onClick={() => setEditingRoleId(role.id)}>
														<Pencil className="h-4 w-4 mr-2" aria-hidden="true" />
														{t("edit_role")}
													</DropdownMenuItem>
												)}
												{canDelete && (
													<>
														<DropdownMenuSeparator />
														<AlertDialog>
															<AlertDialogTrigger asChild>
																<DropdownMenuItem onSelect={(e) => e.preventDefault()}>
																	<Trash2 className="h-4 w-4 mr-2" aria-hidden="true" />
																	{t("roles_delete_role")}
																</DropdownMenuItem>
															</AlertDialogTrigger>
															<AlertDialogContent>
																<AlertDialogHeader>
																	<AlertDialogTitle>{t("roles_delete_title")}</AlertDialogTitle>
																	<AlertDialogDescription>
																		{t("roles_delete_desc", { name: role.name })}
																	</AlertDialogDescription>
																</AlertDialogHeader>
																<AlertDialogFooter>
																	<AlertDialogCancel>{t("cancel")}</AlertDialogCancel>
																	<AlertDialogAction
																		onClick={() => onDeleteRole(role.id)}
																		className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
																	>
																		{t("delete")}
																	</AlertDialogAction>
																</AlertDialogFooter>
															</AlertDialogContent>
														</AlertDialog>
													</>
												)}
											</DropdownMenuContent>
										</DropdownMenu>
									</div>
								)}

								<Button
									type="button"
									variant="ghost"
									size="icon"
									aria-label={
										isExpanded
											? t("roles_collapse_role", { name: role.name })
											: t("roles_expand_role", { name: role.name })
									}
									aria-expanded={isExpanded}
									className="size-6 shrink-0 p-1 hover:bg-transparent hover:text-inherit focus-visible:ring-0"
									onClick={() => setExpandedRoleId(isExpanded ? null : role.id)}
								>
									<ChevronRight
										className={cn(
											"h-4 w-4 text-muted-foreground transition-transform duration-200",
											isExpanded && "rotate-90"
										)}
										aria-hidden="true"
									/>
								</Button>
							</div>

							{isExpanded && (
								<div className="border-t border-border/40 px-4 py-3">
									{isFullAccess ? (
										<div className="flex items-center gap-3 py-2">
											<Shield
												className="h-4 w-4 text-muted-foreground shrink-0"
												aria-hidden="true"
											/>
											<p className="text-sm text-muted-foreground">{t("roles_full_access_desc")}</p>
										</div>
									) : (
										<div className="divide-y divide-border/30">
											{sortedCategories.map((category) => {
												const actions = grouped[category];
												const config = getCategoryConfig(t)[category] || {
													label: category,
													icon: FileText,
												};
												const IconComponent = config.icon;
												return (
													<div
														key={category}
														className="flex items-center justify-between gap-3 py-2.5"
													>
														<div className="flex items-center gap-2 shrink-0">
															<IconComponent
																className="h-3.5 w-3.5 text-muted-foreground"
																aria-hidden="true"
															/>
															<span className="text-sm text-muted-foreground">{config.label}</span>
														</div>
														<div className="flex flex-wrap justify-end gap-1">
															{actions.map((action) => (
																<span
																	key={action}
																	className="px-1.5 py-0.5 rounded bg-muted text-muted-foreground text-[11px] font-medium"
																>
																	{ACTION_LABELS[action] || action.replace(/_/g, " ")}
																</span>
															))}
														</div>
													</div>
												);
											})}
										</div>
									)}
								</div>
							)}
						</div>
					);
				})}
			</div>
		</div>
	);
}

// ============ Permissions Editor (shared by Create and Edit) ============

function PermissionsEditor({
	groupedPermissions,
	selectedPermissions,
	onTogglePermission,
	onToggleCategory,
	templateBaseline,
}: {
	groupedPermissions: Record<string, PermissionWithDescription[]>;
	selectedPermissions: string[];
	onTogglePermission: (perm: string) => void;
	onToggleCategory: (category: string) => void;
	templateBaseline?: string[] | null;
}) {
	const t = useTranslations("settings");
	const tRoles = useTranslations("roles");
	const [expandedCategories, setExpandedCategories] = useState<string[]>([]);

	const sortedCategories = useMemo(() => {
		return Object.keys(groupedPermissions).sort((a, b) => {
			const orderA = getCategoryConfig(t)[a]?.order ?? 99;
			const orderB = getCategoryConfig(t)[b]?.order ?? 99;
			return orderA - orderB;
		});
	}, [groupedPermissions]);

	const toggleCategoryExpanded = useCallback((category: string) => {
		setExpandedCategories((prev) =>
			prev.includes(category) ? prev.filter((c) => c !== category) : [...prev, category]
		);
	}, []);

	const getCategoryStats = useCallback(
		(category: string) => {
			const perms = groupedPermissions[category] || [];
			const selected = perms.filter((p) => selectedPermissions.includes(p.value)).length;
			return {
				selected,
				total: perms.length,
				allSelected: selected === perms.length,
			};
		},
		[groupedPermissions, selectedPermissions]
	);

	return (
		<div className="space-y-3">
			<div className="flex items-center justify-between">
				<Label className="text-sm font-medium">
					{t("roles_permissions_selected", { count: selectedPermissions.length })}
				</Label>
				<Button
					type="button"
					variant="ghost"
					size="sm"
					className="text-xs h-7"
					onClick={() =>
						setExpandedCategories(
							expandedCategories.length === sortedCategories.length ? [] : sortedCategories
						)
					}
				>
					{expandedCategories.length === sortedCategories.length
						? t("roles_collapse_all")
						: t("roles_expand_all")}
				</Button>
			</div>

			<div className="space-y-1.5">
				{sortedCategories.map((category) => {
					const config = getCategoryConfig(t)[category] || {
						label: category,
						icon: FileText,
						description: "",
						order: 99,
					};
					const IconComponent = config.icon;
					const stats = getCategoryStats(category);
					const isExpanded = expandedCategories.includes(category);
					const perms = groupedPermissions[category] || [];
					const categoryExceedsTemplate = Boolean(
						templateBaseline &&
							templateBaseline.length > 0 &&
							perms
								.filter((p) => selectedPermissions.includes(p.value))
								.some((p) => !templateBaseline.includes(p.value))
					);

					return (
						<div key={category} className="rounded-lg border border-border/60 overflow-hidden">
							{categoryExceedsTemplate && (
								<div
									data-testid={`exceeds-warning-${category}`}
									className="flex items-center gap-1.5 px-3 py-1 bg-amber-500/10 border-b border-amber-500/20 text-amber-600 dark:text-amber-400 text-xs font-medium"
								>
									<AlertTriangle className="h-3 w-3 shrink-0" aria-hidden="true" />
									<span>{t("exceeds_template")}</span>
								</div>
							)}
							<div className="group/category-header flex items-center justify-between px-3 py-2.5 transition-colors hover:bg-accent hover:text-accent-foreground focus-within:bg-accent focus-within:text-accent-foreground">
								<Button
									type="button"
									variant="ghost"
									aria-expanded={isExpanded}
									className="h-auto min-w-0 flex-1 justify-start gap-2.5 p-0 text-left font-normal hover:bg-transparent hover:text-inherit focus-visible:ring-0"
									onClick={() => toggleCategoryExpanded(category)}
								>
									<IconComponent
										className="h-4 w-4 text-muted-foreground shrink-0"
										aria-hidden="true"
									/>
									<span className="font-medium text-sm">{config.label}</span>
									{categoryExceedsTemplate && (
										<span
											data-testid={`category-warning-chip-${category}`}
											className="hidden sm:inline-flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded-full bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20 font-medium"
										>
											<AlertTriangle className="h-2.5 w-2.5 shrink-0" aria-hidden="true" />
											{t("exceeds_template")}
										</span>
									)}
									<span className="text-[11px] text-muted-foreground tabular-nums">
										{stats.selected}/{stats.total}
									</span>
								</Button>
								<div className="flex items-center gap-2">
									<Checkbox
										checked={stats.allSelected}
										onCheckedChange={() => onToggleCategory(category)}
										aria-label={tRoles("select_all_permissions", { label: config.label })}
									/>
									<Button
										type="button"
										variant="ghost"
										size="icon"
										aria-label={
											isExpanded
												? t("roles_collapse_category", { label: config.label })
												: t("roles_expand_category", { label: config.label })
										}
										aria-expanded={isExpanded}
										className="size-6 p-1 hover:bg-transparent hover:text-inherit focus-visible:ring-0"
										onClick={() => toggleCategoryExpanded(category)}
									>
										<ChevronRight
											className={cn(
												"h-4 w-4 text-muted-foreground transition-transform duration-200",
												isExpanded && "rotate-90"
											)}
											aria-hidden="true"
										/>
									</Button>
								</div>
							</div>

							{isExpanded && (
								<div className="border-t border-border/60">
									<div className="p-2 space-y-0.5">
										{perms.map((perm) => {
											const action = perm.value.split(":")[1];
											const actionLabel = ACTION_LABELS[action] || action.replace(/_/g, " ");
											const isSelected = selectedPermissions.includes(perm.value);

											return (
												<div
													key={perm.value}
													className={cn(
														"flex items-center justify-between gap-3 px-2.5 py-2 rounded-md transition-colors",
														isSelected
															? "bg-muted/60 hover:bg-accent hover:text-accent-foreground"
															: "hover:bg-accent hover:text-accent-foreground"
													)}
												>
													<Button
														type="button"
														variant="ghost"
														className="h-auto flex-1 min-w-0 justify-start p-0 text-left font-normal hover:bg-transparent hover:text-inherit focus-visible:ring-0"
														onClick={() => onTogglePermission(perm.value)}
													>
														<span className="min-w-0">
															<span className="block text-sm font-medium">{actionLabel}</span>
															<span className="block text-xs text-muted-foreground truncate">
																{perm.description}
															</span>
														</span>
													</Button>
													<Checkbox
														checked={isSelected}
														onCheckedChange={() => onTogglePermission(perm.value)}
														className="shrink-0"
													/>
												</div>
											);
										})}
									</div>
								</div>
							)}
						</div>
					);
				})}
			</div>
		</div>
	);
}

// ============ Create Role Dialog ============

function CreateRoleDialog({
	open,
	onOpenChange,
	groupedPermissions,
	onCreateRole,
	cloneRole,
}: {
	open: boolean;
	onOpenChange: (open: boolean) => void;
	groupedPermissions: Record<string, PermissionWithDescription[]>;
	onCreateRole: (data: CreateRoleRequest["data"]) => Promise<Role>;
	cloneRole?: Role | null;
}) {
	const t = useTranslations("settings");
	const [creating, setCreating] = useState(false);
	const [name, setName] = useState("");
	const [description, setDescription] = useState("");
	const [selectedPermissions, setSelectedPermissions] = useState<string[]>([]);
	const [isDefault, setIsDefault] = useState(false);
	const [appliedPreset, setAppliedPreset] = useState<
		keyof ReturnType<typeof getRolePresets> | null
	>(null);
	const rolePresets = useMemo(() => getRolePresets(t), [t]);

	useEffect(() => {
		if (cloneRole) {
			setName(`${cloneRole.name} ${t("roles_copy_suffix")}`);
			setDescription(cloneRole.description || "");
			setSelectedPermissions([...cloneRole.permissions]);
			setIsDefault(false);
		}
	}, [cloneRole]);

	const handleClose = () => {
		onOpenChange(false);
		setName("");
		setDescription("");
		setSelectedPermissions([]);
		setIsDefault(false);
		setAppliedPreset(null);
	};

	const handleCreate = async () => {
		if (!name.trim()) {
			toast.error(t("roles_name_required"));
			return;
		}

		setCreating(true);
		try {
			await onCreateRole({
				name: name.trim(),
				description: description.trim() || null,
				permissions: selectedPermissions,
				is_default: isDefault,
			});
			handleClose();
		} catch (error) {
			console.error("Failed to create role:", error);
		} finally {
			setCreating(false);
		}
	};

	const togglePermission = useCallback((perm: string) => {
		setSelectedPermissions((prev) =>
			prev.includes(perm) ? prev.filter((p) => p !== perm) : [...prev, perm]
		);
	}, []);

	const toggleCategory = useCallback(
		(category: string) => {
			const categoryPerms = groupedPermissions[category]?.map((p) => p.value) || [];
			const allSelected = categoryPerms.every((p) => selectedPermissions.includes(p));

			if (allSelected) {
				setSelectedPermissions((prev) => prev.filter((p) => !categoryPerms.includes(p)));
			} else {
				setSelectedPermissions((prev) => [...new Set([...prev, ...categoryPerms])]);
			}
		},
		[groupedPermissions, selectedPermissions]
	);

	const applyPreset = useCallback(
		(presetKey: keyof ReturnType<typeof getRolePresets>) => {
			const preset = rolePresets[presetKey];
			setSelectedPermissions(preset.permissions);
			setAppliedPreset(presetKey);
			if (!name.trim()) {
				setName(preset.name);
				setDescription(preset.description);
			}
			toast.success(t("roles_preset_applied", { name: preset.name }));
		},
		[name]
	);

	return (
		<Dialog open={open} onOpenChange={(v) => (v ? onOpenChange(true) : handleClose())}>
			<DialogContent className="!flex !flex-col w-[92vw] max-w-[92vw] sm:max-w-2xl p-0 gap-0 max-h-[85vh] overflow-hidden">
				<DialogHeader className="px-5 pt-5 pb-4 shrink-0">
					<DialogTitle className="text-lg">{t("roles_create_custom_title")}</DialogTitle>
					<DialogDescription className="text-sm text-muted-foreground">
						{t("roles_define_permissions_desc")}
					</DialogDescription>
				</DialogHeader>
				<div className="flex-1 min-h-0 overflow-y-auto">
					<div className="px-5 py-5 space-y-5">
						<div className="space-y-2">
							<Label className="text-sm font-medium">{t("roles_start_from_template")}</Label>
							<div className="grid grid-cols-3 gap-2">
								{Object.entries(rolePresets).map(([key, preset]) => (
									<Button
										key={key}
										type="button"
										variant="outline"
										onClick={() => applyPreset(key as keyof typeof rolePresets)}
										className={cn(
											"h-auto p-3 whitespace-normal transition-colors hover:bg-accent hover:text-accent-foreground",
											"flex items-center justify-center text-center sm:block sm:text-left",
											selectedPermissions.length > 0 &&
												preset.permissions.every((p) => selectedPermissions.includes(p))
												? "border-foreground/30 bg-muted/40"
												: "border-border/60"
										)}
									>
										<span className="font-medium text-sm">{preset.name}</span>
										<p className="hidden sm:block text-xs text-muted-foreground mt-0.5 line-clamp-2">
											{preset.description}
										</p>
									</Button>
								))}
							</div>
						</div>

						<div className="grid grid-cols-2 gap-3">
							<div className="space-y-1.5">
								<Label htmlFor="role-name">{t("roles_name_label")} *</Label>
								<Input
									id="role-name"
									maxLength={100}
									placeholder={t("roles_name_placeholder")}
									value={name}
									onChange={(e) => setName(e.target.value)}
								/>
							</div>
							<div className="space-y-1.5">
								<Label htmlFor="role-description">{t("roles_description_label")}</Label>
								<Input
									id="role-description"
									maxLength={500}
									placeholder={t("roles_description_placeholder")}
									value={description}
									onChange={(e) => setDescription(e.target.value)}
								/>
							</div>
						</div>

						<div className="flex items-center gap-3 p-3 rounded-lg bg-muted/40">
							<Checkbox
								id="is-default"
								checked={isDefault}
								onCheckedChange={(checked) => setIsDefault(checked === true)}
							/>
							<div className="flex-1">
								<Label htmlFor="is-default" className="cursor-pointer font-medium text-sm">
									{t("roles_set_default")}
								</Label>
								<p className="text-xs text-muted-foreground">{t("roles_default_role_desc")}</p>
							</div>
						</div>

						<PermissionsEditor
							groupedPermissions={groupedPermissions}
							selectedPermissions={selectedPermissions}
							onTogglePermission={togglePermission}
							onToggleCategory={toggleCategory}
							templateBaseline={appliedPreset ? rolePresets[appliedPreset].permissions : null}
						/>
					</div>
				</div>
				<div className="flex items-center justify-end gap-3 px-5 py-3 shrink-0">
					<Button variant="secondary" onClick={handleClose}>
						{t("cancel")}
					</Button>
					<Button onClick={handleCreate} disabled={creating || !name.trim()}>
						{creating ? (
							<>
								<Spinner size="sm" className="mr-2" />
								{t("roles_creating")}
							</>
						) : (
							t("roles_create_role")
						)}
					</Button>
				</div>
			</DialogContent>
		</Dialog>
	);
}

// ============ Edit Role Dialog ============

function EditRoleDialog({
	open,
	onOpenChange,
	role,
	groupedPermissions,
	onUpdateRole,
}: {
	open: boolean;
	onOpenChange: (open: boolean) => void;
	role: Role;
	groupedPermissions: Record<string, PermissionWithDescription[]>;
	onUpdateRole: (
		roleId: number,
		data: {
			name?: string;
			description?: string | null;
			permissions?: string[];
			is_default?: boolean;
		}
	) => Promise<Role>;
}) {
	const t = useTranslations("settings");
	const [saving, setSaving] = useState(false);
	const [name, setName] = useState(role.name);
	const [description, setDescription] = useState(role.description || "");
	const [selectedPermissions, setSelectedPermissions] = useState<string[]>(role.permissions);
	const [isDefault, setIsDefault] = useState(role.is_default);

	useEffect(() => {
		if (open) {
			setName(role.name);
			setDescription(role.description || "");
			setSelectedPermissions(role.permissions);
			setIsDefault(role.is_default);
		}
	}, [open, role]);

	const handleSave = async () => {
		if (!name.trim()) {
			toast.error(t("roles_name_required"));
			return;
		}

		setSaving(true);
		try {
			await onUpdateRole(role.id, {
				name: name.trim(),
				description: description.trim() || null,
				permissions: selectedPermissions,
				is_default: isDefault,
			});
			toast.success(t("roles_updated_success"));
			onOpenChange(false);
		} catch (error) {
			console.error("Failed to update role:", error);
			toast.error(t("roles_update_failed"));
		} finally {
			setSaving(false);
		}
	};

	const togglePermission = useCallback((perm: string) => {
		setSelectedPermissions((prev) =>
			prev.includes(perm) ? prev.filter((p) => p !== perm) : [...prev, perm]
		);
	}, []);

	const toggleCategory = useCallback(
		(category: string) => {
			const categoryPerms = groupedPermissions[category]?.map((p) => p.value) || [];
			const allSelected = categoryPerms.every((p) => selectedPermissions.includes(p));

			if (allSelected) {
				setSelectedPermissions((prev) => prev.filter((p) => !categoryPerms.includes(p)));
			} else {
				setSelectedPermissions((prev) => [...new Set([...prev, ...categoryPerms])]);
			}
		},
		[groupedPermissions, selectedPermissions]
	);

	return (
		<Dialog open={open} onOpenChange={onOpenChange}>
			<DialogContent className="!flex !flex-col w-[92vw] max-w-[92vw] sm:max-w-2xl p-0 gap-0 max-h-[85vh] overflow-hidden">
				<DialogHeader className="px-5 py-4 shrink-0">
					<DialogTitle className="text-base">{t("edit_role")}</DialogTitle>
					<DialogDescription className="text-xs">
						{t("roles_modify_permissions_desc", { name: role.name })}
					</DialogDescription>
				</DialogHeader>
				<div className="flex-1 min-h-0 overflow-y-auto">
					<div className="px-5 py-5 space-y-5">
						<div className="grid grid-cols-2 gap-3">
							<div className="space-y-1.5">
								<Label htmlFor="edit-role-name">{t("roles_name_label")} *</Label>
								<Input
									id="edit-role-name"
									maxLength={100}
									placeholder={t("roles_name_placeholder")}
									value={name}
									onChange={(e) => setName(e.target.value)}
								/>
							</div>
							<div className="space-y-1.5">
								<Label htmlFor="edit-role-description">{t("roles_description_label")}</Label>
								<Input
									id="edit-role-description"
									maxLength={500}
									placeholder={t("roles_description_placeholder")}
									value={description}
									onChange={(e) => setDescription(e.target.value)}
								/>
							</div>
						</div>

						<div className="flex items-center gap-3 p-3 rounded-lg bg-muted/40">
							<Checkbox
								id="edit-is-default"
								checked={isDefault}
								onCheckedChange={(checked) => setIsDefault(checked === true)}
							/>
							<div className="flex-1">
								<Label htmlFor="edit-is-default" className="cursor-pointer font-medium text-sm">
									{t("roles_set_default")}
								</Label>
								<p className="text-xs text-muted-foreground">{t("roles_default_role_desc")}</p>
							</div>
						</div>

						<PermissionsEditor
							groupedPermissions={groupedPermissions}
							selectedPermissions={selectedPermissions}
							onTogglePermission={togglePermission}
							onToggleCategory={toggleCategory}
						/>
					</div>
				</div>
				<div className="flex items-center justify-end gap-3 px-5 py-3 border-t shrink-0">
					<Button variant="secondary" onClick={() => onOpenChange(false)}>
						{t("cancel")}
					</Button>
					<Button onClick={handleSave} disabled={saving || !name.trim()}>
						{saving ? (
							<>
								<Spinner size="sm" className="mr-2" />
								{t("saving")}
							</>
						) : (
							t("save_changes")
						)}
					</Button>
				</div>
			</DialogContent>
		</Dialog>
	);
}
