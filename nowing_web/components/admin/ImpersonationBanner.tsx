import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useState } from "react";
import { useSession } from "@/hooks/use-session";
import { adminUsersApiService } from "@/lib/apis/admin-users-api.service";

export const ImpersonationBanner = () => {
	const t = useTranslations("admin");
	const router = useRouter();
	const session = useSession();
	const [timeLeft, setTimeLeft] = useState(0);

	const accessExpiresAt = session.accessExpiresAt;

	useEffect(() => {
		if (!accessExpiresAt) return;
		const update = () => {
			const remaining = Math.max(0, accessExpiresAt - Math.floor(Date.now() / 1000));
			setTimeLeft(remaining);
		};
		update();
		const id = setInterval(update, 1000);
		return () => clearInterval(id);
	}, [accessExpiresAt]);

	const handleExit = useCallback(async () => {
		try {
			await adminUsersApiService.exitImpersonation();
			// Invalidate the cached session before navigating, otherwise the
			// stale react-query entry keeps isImpersonation=true and the banner
			// stays on screen after a successful exit.
			await session.refresh();
			router.push("/admin/users");
		} catch (e) {
			console.error(e);
		}
	}, [router, session.refresh]);

	useEffect(() => {
		const handleEsc = async (e: KeyboardEvent) => {
			if (e.key === "Escape") {
				await handleExit();
			}
		};
		window.addEventListener("keydown", handleEsc);
		return () => window.removeEventListener("keydown", handleEsc);
	}, [handleExit]);

	const minutes = Math.floor(timeLeft / 60);
	const seconds = timeLeft % 60;

	return (
		<div className="fixed inset-0 pointer-events-none z-[9999]">
			<div className="fixed inset-0 border-4 border-amber-500/80 pointer-events-none" />
			<div className="fixed top-0 left-0 right-0 h-10 bg-amber-500 flex items-center justify-between px-4 pointer-events-auto shadow-md">
				<span className="text-black font-semibold text-sm">
					{t("impersonation_banner", {
						user: session.targetUser || t("impersonation_unknown_user"),
						time: `${minutes}:${seconds.toString().padStart(2, "0")}`,
					})}
				</span>
				<button
					type="button"
					onClick={handleExit}
					className="bg-black text-white px-3 py-1 rounded text-sm hover:bg-gray-800"
				>
					{t("impersonation_exit")}
				</button>
			</div>
		</div>
	);
};
