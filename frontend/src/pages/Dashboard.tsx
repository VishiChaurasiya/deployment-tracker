import { useAsync } from "@/hooks/useAsync";
import * as api from "@/api/client";
import { Card } from "@/components/Card";
import { StatusBadge } from "@/components/StatusBadge";
import { Spinner } from "@/components/Spinner";
import { ErrorAlert } from "@/components/ErrorAlert";
import { EmptyState } from "@/components/EmptyState";
import { timeAgo } from "@/lib/utils";
import { Activity, Server, CheckCircle, XCircle } from "lucide-react";
import { Link } from "react-router-dom";
import type { DeploymentStatus } from "@/types";

export function Dashboard() {
  const services = useAsync(() => api.listServices(), []);
  const deployments = useAsync(() => api.listDeployments(), []);
  const timeline = useAsync(() => api.getTimeline(15), []);

  if (services.loading || deployments.loading) return <Spinner />;
  if (services.error) return <ErrorAlert message={services.error} onRetry={services.refetch} />;

  const allDeploys = deployments.data ?? [];
  const successCount = allDeploys.filter((d) => d.status === "success").length;
  const failedCount = allDeploys.filter((d) => d.status === "failed").length;
  const activeCount = allDeploys.filter(
    (d) => d.status === "in_progress" || d.status === "pending"
  ).length;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground">
          Overview of your deployment pipeline
        </p>
      </div>

      {/* Stats cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          icon={<Server className="h-5 w-5" />}
          label="Services"
          value={services.data?.length ?? 0}
        />
        <StatCard
          icon={<Activity className="h-5 w-5" />}
          label="Active Deploys"
          value={activeCount}
        />
        <StatCard
          icon={<CheckCircle className="h-5 w-5" />}
          label="Successful"
          value={successCount}
          color="text-green-600"
        />
        <StatCard
          icon={<XCircle className="h-5 w-5" />}
          label="Failed"
          value={failedCount}
          color="text-red-600"
        />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Recent deployments */}
        <Card title="Recent Deployments">
          {allDeploys.length === 0 ? (
            <EmptyState
              title="No deployments yet"
              description="Create your first deployment from a service page."
            />
          ) : (
            <div className="space-y-3">
              {allDeploys.slice(0, 8).map((d) => (
                <Link
                  key={d.id}
                  to={`/deployments/${d.id}`}
                  className="flex items-center justify-between rounded-md border border-border p-3 transition-colors hover:bg-accent/30"
                >
                  <div>
                    <span className="font-medium">
                      {d.service?.name ?? "Unknown"}
                    </span>
                    <span className="mx-2 text-muted-foreground">v{d.version}</span>
                    <span className="text-xs text-muted-foreground">
                      → {d.environment?.name}
                    </span>
                  </div>
                  <div className="flex items-center gap-3">
                    <StatusBadge status={d.status} />
                    <span className="text-xs text-muted-foreground">
                      {timeAgo(d.created_at)}
                    </span>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </Card>

        {/* Activity timeline */}
        <Card title="Activity Timeline">
          {!timeline.data || timeline.data.length === 0 ? (
            <EmptyState
              title="No activity yet"
              description="Actions on deployments will appear here."
            />
          ) : (
            <div className="space-y-3">
              {timeline.data.map((log) => (
                <div
                  key={log.id}
                  className="flex items-start gap-3 border-l-2 border-border pl-4"
                >
                  <div className="flex-1">
                    <p className="text-sm">
                      <span className="font-medium">{log.performed_by}</span>{" "}
                      <span className="text-muted-foreground">
                        {log.action}
                      </span>{" "}
                      a deployment
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {timeAgo(log.created_at)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}

function StatCard({
  icon,
  label,
  value,
  color,
}: {
  icon: React.ReactNode;
  label: string;
  value: number;
  color?: string;
}) {
  return (
    <div className="rounded-lg border border-border bg-card p-4 shadow-sm">
      <div className="flex items-center gap-2 text-muted-foreground">
        {icon}
        <span className="text-sm">{label}</span>
      </div>
      <p className={`mt-2 text-3xl font-bold ${color ?? ""}`}>{value}</p>
    </div>
  );
}
