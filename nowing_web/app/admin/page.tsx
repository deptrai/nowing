import { redirect } from "next/navigation";

export default function AdminIndexPage() {
	// /admin has no dashboard of its own — land on the first admin section.
	redirect("/admin/users");
}
