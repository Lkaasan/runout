import { notFound } from "next/navigation";
import { api } from "@/api/client";
import { EntityView } from "@/components/EntityView";

export const dynamic = "force-dynamic";

export default async function StudioRoute({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const { data, response } = await api.GET("/studios/{slug}", { params: { path: { slug } } });
  if (response.status === 404) notFound();
  if (!data) throw new Error(`GET /studios/{slug} failed: ${response.status}`);

  return <EntityView entity={data} />;
}
