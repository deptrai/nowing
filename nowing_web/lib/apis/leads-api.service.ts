import {
	type Campaign,
	type CampaignCreateInput,
	type CampaignLeadListResponse,
	type CampaignListResponse,
	type CampaignRun,
	type CampaignRunListResponse,
	type CampaignUpdateInput,
	campaignLeadListResponseSchema,
	campaignListResponseSchema,
	campaignRunListResponseSchema,
	campaignRunSchema,
	campaignSchema,
	type WorkbenchLead,
	workbenchLeadSchema,
} from "@/contracts/types/campaign.types";
import {
	type CompanyGraph,
	type ContactUnlockResponse,
	companyGraphSchema,
	contactUnlockResponseSchema,
	type Lead,
	type LeadListResponse,
	type ListLeadsParams,
	leadListResponseSchema,
	leadSchema,
	type ReverseIcpResponse,
	reverseIcpResponseSchema,
	type ZaloDraftResponse,
	type ZnsSendRequest,
	type ZnsSendResponse,
	zaloDraftResponseSchema,
	znsSendResponseSchema,
} from "@/contracts/types/leads.types";
import {
	campaignPlanResponseSchema,
	leadGenOrchestratorResultSchema,
	sourcePlanAllocationSchema,
	type CampaignPlanResponse,
	type LeadGenOrchestratorResult,
	type SourcePlanAllocation,
} from "@/contracts/types/campaign.types";
import { z } from "zod";

import { baseApiService } from "./base-api.service";

const base = (workspaceId: number | string) => `/api/v1/workspaces/${workspaceId}`;

class LeadsApiService {
	analyzeReverseIcp = async (
		workspaceId: number | string,
		url: string,
		customInstructions?: string
	): Promise<ReverseIcpResponse> => {
		return baseApiService.post(`${base(workspaceId)}/leads/reverse-icp`, reverseIcpResponseSchema, {
			body: { url, custom_instructions: customInstructions },
		});
	};

	listLeads = async (
		workspaceId: number | string,
		params: ListLeadsParams = {}
	): Promise<LeadListResponse> => {
		const qs = new URLSearchParams();
		if (params.client_id) qs.set("client_id", params.client_id);
		if (params.source) qs.set("source", params.source);
		if (params.intent) qs.set("intent", params.intent);
		if (params.min_score !== undefined) qs.set("min_score", String(params.min_score));
		if (params.status) qs.set("status", params.status);
		if (params.search) qs.set("search", params.search);
		if (params.sort) qs.set("sort", params.sort);
		if (params.limit !== undefined) qs.set("limit", String(params.limit));
		if (params.offset !== undefined) qs.set("offset", String(params.offset));

		const query = qs.toString();
		return baseApiService.get(
			`${base(workspaceId)}/leads${query ? `?${query}` : ""}`,
			leadListResponseSchema
		);
	};

	getLead = async (workspaceId: number | string, leadId: string): Promise<Lead> => {
		return baseApiService.get(`${base(workspaceId)}/leads/${leadId}`, leadSchema);
	};

	updateLeadStatus = async (
		workspaceId: number | string,
		leadId: string,
		status: string
	): Promise<Lead> => {
		return baseApiService.patch(`${base(workspaceId)}/leads/${leadId}/status`, leadSchema, {
			body: { status },
		});
	};

	getCompanyGraph = async (
		workspaceId: number | string,
		companyName: string
	): Promise<CompanyGraph> => {
		return baseApiService.get(
			`${base(workspaceId)}/companies/${encodeURIComponent(companyName)}/graph`,
			companyGraphSchema
		);
	};

	getZaloDraft = async (
		workspaceId: number | string,
		leadId: string,
		customContext?: string
	): Promise<ZaloDraftResponse> => {
		return baseApiService.post(
			`${base(workspaceId)}/leads/${leadId}/zalo-draft`,
			zaloDraftResponseSchema,
			{
				body: { custom_context: customContext },
			}
		);
	};

	sendZns = async (
		workspaceId: number | string,
		leadId: string,
		data: ZnsSendRequest
	): Promise<ZnsSendResponse> => {
		return baseApiService.post(
			`${base(workspaceId)}/leads/${leadId}/zns-send`,
			znsSendResponseSchema,
			{
				body: data,
			}
		);
	};

	unlockContact = async (
		workspaceId: number | string,
		leadId: string,
		contactId: string
	): Promise<ContactUnlockResponse> => {
		return baseApiService.post(
			`${base(workspaceId)}/leads/${leadId}/contacts/${contactId}/unlock`,
			contactUnlockResponseSchema
		);
	};

	relockContact = async (
		workspaceId: number | string,
		leadId: string,
		contactId: string
	): Promise<ContactUnlockResponse> => {
		return baseApiService.post(
			`${base(workspaceId)}/leads/${leadId}/contacts/${contactId}/relock`,
			contactUnlockResponseSchema
		);
	};

	reportInvalidPhone = async (
		workspaceId: number | string,
		leadId: string,
		reason: string
	): Promise<{
		refunded: boolean;
		refund_amount_credits: number | null;
		message?: string;
	}> => {
		return baseApiService.post(
			`${base(workspaceId)}/leads/${leadId}/report-invalid-phone`,
			z.object({
				refunded: z.boolean(),
				refund_amount_credits: z.number().nullable().optional(),
				message: z.string().optional(),
			}),
			{ body: { reason } }
		);
	};

	// Campaign Management APIs (Story 21.15)
	// 45.1: params page/page_size/include_implicit khớp backend list_campaigns
	// (trước gửi limit/offset → backend bỏ qua, pagination chết lặng).
	listCampaigns = async (
		workspaceId: number | string,
		params: {
			page?: number;
			page_size?: number;
			status?: string;
			include_implicit?: boolean;
		} = {}
	): Promise<CampaignListResponse> => {
		const qs = new URLSearchParams();
		if (params.page !== undefined) qs.set("page", String(params.page));
		if (params.page_size !== undefined) qs.set("page_size", String(params.page_size));
		if (params.status) qs.set("status", params.status);
		if (params.include_implicit) qs.set("include_implicit", "true");
		const query = qs.toString();
		return baseApiService.get(
			`${base(workspaceId)}/campaigns${query ? `?${query}` : ""}`,
			campaignListResponseSchema
		);
	};

	getCampaign = async (workspaceId: number | string, campaignId: string): Promise<Campaign> => {
		return baseApiService.get(`${base(workspaceId)}/campaigns/${campaignId}`, campaignSchema);
	};

	createCampaign = async (
		workspaceId: number | string,
		input: CampaignCreateInput
	): Promise<Campaign> => {
		return baseApiService.post(`${base(workspaceId)}/campaigns`, campaignSchema, { body: input });
	};

	updateCampaign = async (
		workspaceId: number | string,
		campaignId: string,
		input: CampaignUpdateInput
	): Promise<Campaign> => {
		return baseApiService.patch(`${base(workspaceId)}/campaigns/${campaignId}`, campaignSchema, {
			body: input,
		});
	};



	// Global Scraper Adapter Health & Location Coverage Status (Story 26.28)
	getSourceStatuses = async (
		workspaceId: number | string,
		params: { province_code?: string; district_codes?: string[] } = {}
	): Promise<SourcePlanAllocation[]> => {
		const qs = new URLSearchParams();
		if (params.province_code) qs.set("province_code", params.province_code);
		if (params.district_codes && params.district_codes.length > 0) {
			for (const dc of params.district_codes) {
				qs.append("district_codes", dc);
			}
		}
		const query = qs.toString();
		return baseApiService.get(
			`${base(workspaceId)}/campaigns/sources/status${query ? `?${query}` : ""}`,
			z.array(sourcePlanAllocationSchema)
		);
	};

	// Pre-Flight Campaign Plan (Story 26.27)
	planCampaign = async (
		workspaceId: number | string,
		spec: CampaignCreateInput
	): Promise<CampaignPlanResponse> => {
		return baseApiService.post(
			`${base(workspaceId)}/campaigns/plan`,
			campaignPlanResponseSchema,
			{ body: spec }
		);
	};

	executeCampaign = async (
		workspaceId: number | string,
		spec: CampaignCreateInput,
		persist = true
	): Promise<LeadGenOrchestratorResult> => {
		return baseApiService.post(
			`${base(workspaceId)}/campaigns/execute?persist=${persist}`,
			leadGenOrchestratorResultSchema,
			{ body: spec }
		);
	};

	// 45.1: backend launch trả run-shape, KHÔNG phải campaign — parse
	// campaignRunSchema (trước safeParse campaignSchema luôn fail lặng).
	launchCampaign = async (
		workspaceId: number | string,
		campaignId: string
	): Promise<CampaignRun> => {
		return baseApiService.post(
			`${base(workspaceId)}/campaigns/${campaignId}/launch`,
			campaignRunSchema
		);
	};

	pauseCampaign = async (workspaceId: number | string, campaignId: string): Promise<Campaign> => {
		return baseApiService.post(
			`${base(workspaceId)}/campaigns/${campaignId}/pause`,
			campaignSchema
		);
	};

	// Epic 45.2 — run history + campaign leads (paged server-side).
	listCampaignRuns = async (
		workspaceId: number | string,
		campaignId: string,
		params: { page?: number; page_size?: number } = {}
	): Promise<CampaignRunListResponse> => {
		const qs = new URLSearchParams();
		if (params.page !== undefined) qs.set("page", String(params.page));
		if (params.page_size !== undefined) qs.set("page_size", String(params.page_size));
		const query = qs.toString();
		return baseApiService.get(
			`${base(workspaceId)}/campaigns/${campaignId}/runs${query ? `?${query}` : ""}`,
			campaignRunListResponseSchema
		);
	};

	getCampaignLeads = async (
		workspaceId: number | string,
		campaignId: string,
		params: { page?: number; page_size?: number } = {}
	): Promise<CampaignLeadListResponse> => {
		const qs = new URLSearchParams();
		if (params.page !== undefined) qs.set("page", String(params.page));
		if (params.page_size !== undefined) qs.set("page_size", String(params.page_size));
		const query = qs.toString();
		return baseApiService.get(
			`${base(workspaceId)}/campaigns/${campaignId}/leads${query ? `?${query}` : ""}`,
			campaignLeadListResponseSchema
		);
	};

	qualifyLead = async (
		workspaceId: number | string,
		leadId: string,
		sdrStatus: string,
		note?: string
	): Promise<WorkbenchLead> => {
		return baseApiService.post(
			`${base(workspaceId)}/leads/${leadId}/qualify`,
			workbenchLeadSchema,
			{ body: { sdr_status: sdrStatus, note } }
		);
	};
}

export const leadsApiService = new LeadsApiService();
