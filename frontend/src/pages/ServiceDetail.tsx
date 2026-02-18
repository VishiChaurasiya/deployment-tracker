import { useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useAsync } from "@/hooks/useAsync";
import * as api from "@/api/client";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";
import { StatusBadge } from "@/components/StatusBadge";
import { Spinner } from "@/components/Spinner";
import { ErrorAlert } from "@/components/ErrorAlert";
import { EmptyState } from "@/components/EmptyState";
import { timeAgo } from "@/lib/utils";
import { extractError } from "@/api/client";
import { ArrowLeft, Rocket } from "lucide-react";
import type { DeploymentStatus } from "@/types";

export function ServiceDetail() {
  const { id } = useParams<{ id: string }>();
  const service = useAsync(() => api.getService(id!), [id]);
  const environments = useAsync(() => api.listEnvironments(), []);
  const deployments = useAsync(
    () => api.listDeployments({ service_id: id }),
    [id]
  );
  const [showDeploy, setShowDeploy] = useState(false);

  if (service.loading || environments.loading || deployments.loading)
    return <Spinner />;
  if (service.error)
    return <ErrorAlert message={service.error} onRetry={service.refetch} />;
  if (!service.data) return <ErrorAlert message="Service not found" />;

  const svc = service.data;
  const envs = environments.data ?? [];
  const deploys = deployments.data ?? [];

  return (
    <div className="space-y-6">
      <div>
        <Link
          to="/services"
          className="mb-2 inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Services
        </Link>
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">{svc.name}</h1>
            {svc.description && (
              <p className="text-muted-foreground">{svc.description}</p>
            )}
          </div>
          <Button onClick={() => setShowDeploy(true)}>
            <Rocket className="mr-2 h-4 w-4" />
            New Deployment
          </Button>
        </div>
      </div>

      {/* Environment Status */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        {envs.map((env) => {
          const envDeploys = deploys.filter(
            (d) => d.environment_id === env.id
          );
          const latest = envDeploys[0];
          return (
            <div
              key={env.id}
              className="rounded-lg border border-border bg-card p-4 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <h3 className="font-semibold capitalize">{env.name}</h3>
                {env.requires_approval && (
                  <span className="rounded bg-yellow-100 px-2 py-0.5 text-xs text-yellow-800">
                    Approval required
                  </span>
                )}
              </div>
              {latest ? (
                <div className="mt-3">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-mono">v{latest.version}</span>
                    <StatusBadge status={latest.status} />
                  </div>
                  <p className="mt-1 text-xs text-muted-foreground">
                    {timeAgo(latest.created_at)} by {latest.initiated_by}
                  </p>
                </div>
              ) : (
                <p className="mt-3 text-sm text-muted-foreground">
                  No deployments yet
                </p>
              )}
            </div>
          );
        })}
      </div>

      {showDeploy && (
        <CreateDeploymentForm
          serviceId={id!}
          environments={envs}
          onCreated={() => {
            setShowDeploy(false);
            deployments.refetch();
          }}
          onCancel={() => setShowDeploy(false)}
        />
      )}

      {/* Deployment History */}
      <Card title="Deployment History">
        {deploys.length === 0 ? (
          <EmptyState
            title="No deployments"
            description="Deploy a version to get started."
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-muted-foreground">
                  <th className="pb-2 font-medium">Version</th>
                  <th className="pb-2 font-medium">Environment</th>
                  <th className="pb-2 font-medium">Status</th>
                  <th className="pb-2 font-medium">Initiated By</th>
                  <th className="pb-2 font-medium">Created</th>
                  <th className="pb-2 font-medium"></th>
                </tr>
              </thead>
              <tbody>
                {deploys.map((d) => (
                  <tr
                    key={d.id}
                    className="border-b border-border last:border-0"
                  >
                    <td className="py-3 font-mono">{d.version}</td>
                    <td className="py-3 capitalize">
                      {d.environment?.name ?? "—"}
                    </td>
                    <td className="py-3">
                      <StatusBadge status={d.status} />
                    </td>
                    <td className="py-3">{d.initiated_by}</td>
                    <td className="py-3 text-muted-foreground">
                      {timeAgo(d.created_at)}
                    </td>
                    <td className="py-3">
                      <Link
                        to={`/deployments/${d.id}`}
                        className="text-primary hover:underline"
                      >
                        Details
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}

function CreateDeploymentForm({
  serviceId,
  environments,
  onCreated,
  onCancel,
}: {
  serviceId: string;
  environments: { id: string; name: string }[];
  onCreated: () => void;
  onCancel: () => void;
}) {
  const [envId, setEnvId] = useState(environments[0]?.id ?? "");
  const [version, setVersion] = useState("");
  const [initiatedBy, setInitiatedBy] = useState("");
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setFormError(null);
    setSubmitting(true);

    try {
      await api.createDeployment({
        service_id: serviceId,
        environment_id: envId,
        version: version.trim(),
        initiated_by: initiatedBy.trim(),
      });
      onCreated();
    } catch (err) {
      setFormError(extractError(err));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Card title="New Deployment">
      <form onSubmit={handleSubmit} className="space-y-4">
        {formError && <ErrorAlert message={formError} />}

        <div>
          <label className="mb-1 block text-sm font-medium">
            Environment *
          </label>
          <select
            value={envId}
            onChange={(e) => setEnvId(e.target.value)}
            className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
          >
            {environments.map((env) => (
              <option key={env.id} value={env.id}>
                {env.name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="mb-1 block text-sm font-medium">Version *</label>
          <input
            type="text"
            value={version}
            onChange={(e) => setVersion(e.target.value)}
            placeholder="e.g., 1.0.0"
            required
            className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
          />
          <p className="mt-1 text-xs text-muted-foreground">
            Must follow semver format (e.g., 1.0.0, v2.1.3-beta.1)
          </p>
        </div>

        <div>
          <label className="mb-1 block text-sm font-medium">
            Initiated By *
          </label>
          <input
            type="text"
            value={initiatedBy}
            onChange={(e) => setInitiatedBy(e.target.value)}
            placeholder="Your name"
            required
            className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
          />
        </div>

        <div className="flex gap-2">
          <Button
            type="submit"
            disabled={submitting || !version.trim() || !initiatedBy.trim()}
          >
            {submitting ? "Creating..." : "Create Deployment"}
          </Button>
          <Button type="button" variant="ghost" onClick={onCancel}>
            Cancel
          </Button>
        </div>
      </form>
    </Card>
  );
}
