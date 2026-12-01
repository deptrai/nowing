"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useTranslations } from "next-intl";
import type { FC } from "react";
import { useRef, useState } from "react";
import { useForm } from "react-hook-form";
import * as z from "zod";
import {
	Form,
	FormControl,
	FormDescription,
	FormField,
	FormItem,
	FormLabel,
	FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
	Select,
	SelectContent,
	SelectItem,
	SelectTrigger,
	SelectValue,
} from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { Textarea } from "@/components/ui/textarea";
import { EnumConnectorName } from "@/contracts/enums/connector";
import type { ConnectFormProps } from "../index";

const createRssFeedFormSchema = (
	t: (k: string, o?: Record<string, string | number | Date>) => string
) =>
	z.object({
		name: z.string().min(3, {
			message: t("connector_name_min"),
		}),
		feed_urls: z.string().optional(),
	});

type RssFeedFormValues = z.infer<ReturnType<typeof createRssFeedFormSchema>>;

export const RssFeedConnectForm: FC<ConnectFormProps> = ({ onSubmit, isSubmitting }) => {
	const t = useTranslations("assistant");
	const isSubmittingRef = useRef(false);
	const [periodicEnabled, setPeriodicEnabled] = useState(false);
	const [frequencyMinutes, setFrequencyMinutes] = useState("1440");
	const form = useForm<RssFeedFormValues>({
		resolver: zodResolver(createRssFeedFormSchema(t)),
		defaultValues: {
			name: t("rss_name_default"),
			feed_urls: "",
		},
	});

	const handleSubmit = async (values: RssFeedFormValues) => {
		// Prevent multiple submissions
		if (isSubmittingRef.current || isSubmitting) {
			return;
		}

		isSubmittingRef.current = true;
		try {
			const feed_urls = (values.feed_urls ?? "")
				.split("\n")
				.map((u) => u.trim())
				.filter(Boolean);
			await onSubmit({
				name: values.name,
				connector_type: EnumConnectorName.RSS_FEED,
				// Blank list falls back to the backend's default Vietnamese feeds.
				config: feed_urls.length ? { feed_urls } : {},
				is_indexable: true,
				is_active: true,
				last_indexed_at: null,
				periodic_indexing_enabled: periodicEnabled,
				indexing_frequency_minutes: periodicEnabled ? parseInt(frequencyMinutes, 10) : null,
				next_scheduled_at: null,
				periodicEnabled,
				frequencyMinutes,
			});
		} finally {
			isSubmittingRef.current = false;
		}
	};

	return (
		<div className="space-y-6 pb-6">
			<div className="rounded-xl border border-border bg-slate-400/5 dark:bg-white/5 p-3 sm:p-6 space-y-3 sm:space-y-4">
				<Form {...form}>
					<form
						id="rss-feed-connect-form"
						onSubmit={form.handleSubmit(handleSubmit)}
						className="space-y-4 sm:space-y-6"
					>
						<FormField
							control={form.control}
							name="name"
							render={({ field }) => (
								<FormItem>
									<FormLabel className="text-xs sm:text-sm">{t("connector_name")}</FormLabel>
									<FormControl>
										<Input
											className="border-slate-400/20 focus-visible:border-slate-400/40"
											disabled={isSubmitting}
											{...field}
										/>
									</FormControl>
									<FormDescription className="text-[10px] sm:text-xs">
										{t("connector_name_desc")}
									</FormDescription>
									<FormMessage />
								</FormItem>
							)}
						/>

						<FormField
							control={form.control}
							name="feed_urls"
							render={({ field }) => (
								<FormItem>
									<FormLabel className="text-xs sm:text-sm">
										{t("rss_feed_urls_label")}
									</FormLabel>
									<FormControl>
										<Textarea
											rows={4}
											className="border-slate-400/20 focus-visible:border-slate-400/40 font-mono text-xs"
											placeholder={"https://vnexpress.net/rss/tin-moi-nhat.rss\nhttps://tuoitre.vn/rss/tin-moi-nhat.rss"}
											disabled={isSubmitting}
											{...field}
										/>
									</FormControl>
									<FormDescription className="text-[10px] sm:text-xs">
										{t("rss_feed_urls_desc")}
									</FormDescription>
									<FormMessage />
								</FormItem>
							)}
						/>

						{/* Periodic Sync Config */}
						<div className="rounded-xl bg-slate-400/5 dark:bg-white/5 p-3 sm:p-6">
							<div className="flex items-center justify-between">
								<div className="space-y-1">
									<h3 className="font-medium text-sm sm:text-base">
										{t("enable_periodic_sync")}
									</h3>
									<p className="text-xs sm:text-sm text-muted-foreground">
										{t("periodic_sync_desc")}
									</p>
								</div>
								<Switch
									checked={periodicEnabled}
									onCheckedChange={setPeriodicEnabled}
									disabled={isSubmitting}
								/>
							</div>

							{periodicEnabled && (
								<div className="mt-4 pt-4 border-t border-slate-400/20 space-y-3">
									<div className="space-y-2">
										<Label htmlFor="frequency" className="text-xs sm:text-sm">
											{t("sync_frequency")}
										</Label>
										<Select
											value={frequencyMinutes}
											onValueChange={setFrequencyMinutes}
											disabled={isSubmitting}
										>
											<SelectTrigger
												id="frequency"
												className="w-full bg-slate-400/5 dark:bg-slate-400/5 border-slate-400/20 text-xs sm:text-sm"
											>
												<SelectValue placeholder={t("select_frequency")} />
											</SelectTrigger>
											<SelectContent className="z-[100]">
												<SelectItem value="60" className="text-xs sm:text-sm">
													{t("every_hour")}
												</SelectItem>
												<SelectItem value="360" className="text-xs sm:text-sm">
													{t("every_6_hours")}
												</SelectItem>
												<SelectItem value="720" className="text-xs sm:text-sm">
													{t("every_12_hours")}
												</SelectItem>
												<SelectItem value="1440" className="text-xs sm:text-sm">
													{t("daily")}
												</SelectItem>
											</SelectContent>
										</Select>
									</div>
								</div>
							)}
						</div>
					</form>
				</Form>
			</div>
		</div>
	);
};
