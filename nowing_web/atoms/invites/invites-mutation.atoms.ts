import { atomWithMutation } from "jotai-tanstack-query";
import { toast } from "sonner";
import { translateToast } from "@/lib/i18n-toast";
import type {
	AcceptInviteRequest,
	CreateInviteRequest,
	DeleteInviteRequest,
	UpdateInviteRequest,
} from "@/contracts/types/invites.types";
import { invitesApiService } from "@/lib/apis/invites-api.service";
import { cacheKeys } from "@/lib/query-client/cache-keys";
import { queryClient } from "@/lib/query-client/client";

/**
 * Mutation atom for creating an invite
 */
export const createInviteMutationAtom = atomWithMutation(() => ({
	meta: { suppressGlobalErrorToast: true },
	mutationFn: async (request: CreateInviteRequest) => {
		return invitesApiService.createInvite(request);
	},
	onSuccess: (_, variables) => {
		queryClient.invalidateQueries({
			queryKey: cacheKeys.invites.all(variables.workspace_id.toString()),
		});
		toast.success(translateToast("team.invite_created_toast"));
	},
	onError: (error: Error) => {
		console.error("Error creating invite:", error);
		toast.error(translateToast("team.invite_create_failed"));
	},
}));

/**
 * Mutation atom for updating an invite
 */
export const updateInviteMutationAtom = atomWithMutation(() => ({
	meta: { suppressGlobalErrorToast: true },
	mutationFn: async (request: UpdateInviteRequest) => {
		return invitesApiService.updateInvite(request);
	},
	onSuccess: (_, variables) => {
		queryClient.invalidateQueries({
			queryKey: cacheKeys.invites.all(variables.workspace_id.toString()),
		});
		toast.success(translateToast("team.invite_updated_toast"));
	},
	onError: (error: Error) => {
		console.error("Error updating invite:", error);
		toast.error(translateToast("team.invite_update_failed"));
	},
}));

/**
 * Mutation atom for deleting an invite
 */
export const deleteInviteMutationAtom = atomWithMutation(() => ({
	meta: { suppressGlobalErrorToast: true },
	mutationFn: async (request: DeleteInviteRequest) => {
		return invitesApiService.deleteInvite(request);
	},
	onSuccess: (_, variables) => {
		queryClient.invalidateQueries({
			queryKey: cacheKeys.invites.all(variables.workspace_id.toString()),
		});
		toast.success(translateToast("team.invite_deleted_toast"));
	},
	onError: (error: Error) => {
		console.error("Error deleting invite:", error);
		toast.error(translateToast("team.invite_delete_failed"));
	},
}));

/**
 * Mutation atom for accepting an invite
 */
export const acceptInviteMutationAtom = atomWithMutation(() => ({
	meta: { suppressGlobalErrorToast: true },
	mutationFn: async (request: AcceptInviteRequest) => {
		return invitesApiService.acceptInvite(request);
	},
	onSuccess: () => {
		queryClient.invalidateQueries({ queryKey: cacheKeys.workspaces.all });
		toast.success(translateToast("team.invite_accepted_toast"));
	},
	onError: (error: Error) => {
		console.error("Error accepting invite:", error);
		toast.error(translateToast("team.invite_accept_failed"));
	},
}));
