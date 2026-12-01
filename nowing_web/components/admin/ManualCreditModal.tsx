"use client";

import { useTranslations } from "next-intl";
import { type SubmitEvent, useCallback, useEffect, useMemo, useState } from "react";
import {
	adminCreditsApiService,
	type ManualCreditAdjustPayload,
} from "@/lib/apis/admin-credits-api.service";

interface ManualCreditModalProps {
	isOpen: boolean;
	onClose: () => void;
	onSuccess: () => void;
}

function generateIdempotencyKey(): string {
	const cryptoObj: Crypto | undefined = typeof crypto !== "undefined" ? crypto : undefined;
	if (cryptoObj && typeof cryptoObj.randomUUID === "function") {
		return cryptoObj.randomUUID();
	}
	if (cryptoObj && typeof cryptoObj.getRandomValues === "function") {
		const bytes = new Uint8Array(16);
		cryptoObj.getRandomValues(bytes);
		bytes[6] = (bytes[6] & 0x0f) | 0x40;
		bytes[8] = (bytes[8] & 0x3f) | 0x80;
		const parts: string[] = [];
		for (let i = 0; i < 16; i++) {
			const hex = bytes[i].toString(16).padStart(2, "0");
			parts.push([8, 13, 18, 23].includes(i) ? `-${hex}` : hex);
		}
		return parts.join("");
	}
	// ponytail: last-resort fallback for legacy/non-secure contexts. Collision
	// risk is low for single user double-clicks but not suitable for bulk use.
	return `${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

export default function ManualCreditModal({ isOpen, onClose, onSuccess }: ManualCreditModalProps) {
	const t = useTranslations("telemetry");
	const [form, setForm] = useState<ManualCreditAdjustPayload>({
		workspace_id: 0,
		amount_credits: 0,
		direction: "CREDIT",
		reason: "",
		ticket_ref: "",
	});
	const [error, setError] = useState<string | null>(null);
	const [isSubmitting, setIsSubmitting] = useState(false);
	const [idempotencyKey, setIdempotencyKey] = useState(generateIdempotencyKey);

	useEffect(() => {
		if (!isOpen) {
			return;
		}
		setIdempotencyKey(generateIdempotencyKey());
		setError(null);
		setForm({
			workspace_id: 0,
			amount_credits: 0,
			direction: "CREDIT",
			reason: "",
			ticket_ref: "",
		});
	}, [isOpen]);

	const usdValue = useMemo(() => {
		return (form.amount_credits / 100).toFixed(2);
	}, [form.amount_credits]);

	const validate = useCallback((): string | null => {
		if (form.workspace_id <= 0) {
			return t("validation_ws_id");
		}
		if (!Number.isInteger(form.amount_credits) || form.amount_credits <= 0) {
			return t("validation_amount");
		}
		if (form.reason.length < 10) {
			return t("validation_reason");
		}
		if (!form.ticket_ref.trim()) {
			return t("validation_ticket");
		}
		return null;
	}, [form]);

	const handleSubmit = async (e: SubmitEvent<HTMLFormElement>) => {
		e.preventDefault();
		setError(null);

		const validationError = validate();
		if (validationError) {
			setError(validationError);
			return;
		}

		setIsSubmitting(true);
		try {
			await adminCreditsApiService.adjust(form, idempotencyKey);
			onSuccess();
			onClose();
			setForm({
				workspace_id: 0,
				amount_credits: 0,
				direction: "CREDIT",
				reason: "",
				ticket_ref: "",
			});
		} catch (err) {
			const message = err instanceof Error ? err.message : t("failed_submit_adj");
			setError(message);
		} finally {
			setIsSubmitting(false);
		}
	};

	if (!isOpen) return null;

	return (
		<div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
			<div className="w-full max-w-lg rounded-lg bg-white p-6 shadow-xl dark:bg-slate-900">
				<h2 className="mb-4 text-xl font-bold">{t("manual_credit_title")}</h2>

				<form onSubmit={handleSubmit} className="space-y-4">
					<div>
						<label htmlFor="manual-credit-workspace" className="mb-1 block text-sm font-medium">
							{t("workspace_id")}
						</label>
						<input
							id="manual-credit-workspace"
							type="number"
							min={1}
							required
							className="w-full rounded border p-2 font-mono text-sm"
							value={form.workspace_id || ""}
							onChange={(e) =>
								setForm((prev) => ({
									...prev,
									workspace_id: parseInt(e.target.value, 10) || 0,
								}))
							}
						/>
					</div>

					<div>
						<label htmlFor="manual-credit-direction" className="mb-1 block text-sm font-medium">
							{t("direction")}
						</label>
						<select
							id="manual-credit-direction"
							className="w-full rounded border p-2 text-sm"
							value={form.direction}
							onChange={(e) =>
								setForm((prev) => ({
									...prev,
									direction: e.target.value as "CREDIT" | "DEBIT",
								}))
							}
						>
							<option value="CREDIT">{t("credit_topup")}</option>
							<option value="DEBIT">{t("debit_clawback")}</option>
						</select>
					</div>

					<div>
						<label htmlFor="manual-credit-amount" className="mb-1 block text-sm font-medium">
							{t("amount_credits")}
						</label>
						<input
							id="manual-credit-amount"
							type="number"
							min={1}
							required
							className="w-full rounded border p-2 font-mono text-sm"
							value={form.amount_credits || ""}
							onChange={(e) =>
								setForm((prev) => ({
									...prev,
									amount_credits: parseInt(e.target.value, 10) || 0,
								}))
							}
						/>
						<p className="mt-1 text-sm text-slate-500">{t("preview_usd", { usd: usdValue })}</p>
					</div>

					<div>
						<label htmlFor="manual-credit-reason" className="mb-1 block text-sm font-medium">
							{t("reason")}
						</label>
						<textarea
							id="manual-credit-reason"
							required
							minLength={10}
							className="w-full rounded border p-2 text-sm"
							rows={3}
							value={form.reason}
							onChange={(e) => setForm((prev) => ({ ...prev, reason: e.target.value }))}
						/>
					</div>

					<div>
						<label htmlFor="manual-credit-ticket" className="mb-1 block text-sm font-medium">
							{t("ticket_bank_ref")}
						</label>
						<input
							id="manual-credit-ticket"
							type="text"
							required
							className="w-full rounded border p-2 text-sm"
							value={form.ticket_ref}
							onChange={(e) => setForm((prev) => ({ ...prev, ticket_ref: e.target.value }))}
						/>
					</div>

					{error && <div className="rounded bg-red-50 p-2 text-sm text-red-600">{error}</div>}

					<div className="flex justify-end gap-2 pt-2">
						<button
							type="button"
							onClick={onClose}
							className="rounded border px-4 py-2 text-sm hover:bg-slate-50"
						>
							{t("cancel")}
						</button>
						<button
							type="submit"
							disabled={isSubmitting}
							className="rounded bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700 disabled:opacity-50"
						>
							{isSubmitting ? t("submitting") : t("submit_adjustment")}
						</button>
					</div>
				</form>
			</div>
		</div>
	);
}
