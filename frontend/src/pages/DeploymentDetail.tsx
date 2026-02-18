import { useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useAsync } from "@/hooks/useAsync";
import * as api from "@/api/client";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";
import { StatusBadge } from "@/components/StatusBadge";
import { Spinner } from "@/components/Spinner";
import { ErrorAlert } from "@/components/ErrorAlert";
import { formatDateTime, timeAgo } from "@/lib/utils";
import { extractError } from "@/api/client";
import {
  ArrowLeft,
  CheckCircle,
  XCircle,
  PlayCircle,
  ShieldCheck,
  RotateCcw,
} from "lucide-react";
import type { Deployment, DeploymentStatus } from "@/types";

const ACTOR_NAME = "dashboard-user";

export function DeploymentDetail() {
  const { id } = useParams<{ id: string }>();
  const { data, loading, error, refetch } = useAsync(
    () => api.getDeployment(id!),
    [id]
  );
  const [actionError, setActionError] = useState<string | null>(null);
  const [acting, setActing] = useState(false);

  if (loading) return <Spinner />;
  if (error) return <ErrorAlert message={error} onRetry={refetch} />;
  if (!data) return <ErrorAlert message="Deployment not found" />;

  const d = data;

  async function performAction(
    actionFn: () => Promise<Deployment>
  ) {
    setActionError(null);
    setActing(true);
    try {
      await actionFn();
      refetch();
    } catch (err) {
      setActionError(extractError(err));
    } finally {
      setActing(false);
    }
  }

  const actions = getAvailableActions(d.status);

  return (
    <div className="space-y-6">
      <div>
        <Link
          to={`/services/${d.service_id}`}
          className="mb-2 inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to {d.service?.name ?? "Service"}
        </Link>
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">
              Deployment: {d.service?.name} v{d.version}
            </h1>
            <p className="text-muted-foreground">
              → {d.environment?.name} environment
            </p>
          </div>
          <StatusBadge status={d.status} className="text-sm px-3 py-1" />
        </div>
      </div>

      {actionError && <ErrorAlert message={actionError} />}

      {/* Action buttons */}
      {actions.length > 0 && (
        <div className="flex gap-2">
          {actions.includes("approve") && (
            <Button
              onClick={() =>
                performAction(() =>
                  api.approveDeployment(d.id, { performed_by: ACTOR_NAME })
                )
              }
              disabled={acting}
            >
              <ShieldCheck className="mr-2 h-4 w-4" />
              Approve
            </Button>
          )}
          {actions.includes("start") && (
            <Button
              onClick={() =>
                performAction(() =>
                  api.startDeployment(d.id, { performed_by: ACTOR_NAME })
                )
              }
              disabled={acting}
            >
              <PlayCircle className="mr-2 h-4 w-4" />
              Start Deploy
            </Button>
          )}
          {actions.includes("succeed") && (
            <Button
              onClick={() =>
                performAction(() =>
                  api.completeDeployment(d.id, {
                    performed_by: ACTOR_NAME,
                    success: true,
                  })
                )
              }
              disabled={acting}
            >
              <CheckCircle className="mr-2 h-4 w-4" />
              Mark Success
            </Button>
          )}
          {actions.includes("fail") && (
            <Button
              variant="danger"
              onClick={() =>
                performAction(() =>
                  api.completeDeployment(d.id, {
                    performed_by: ACTOR_NAME,
                    success: false,
                  })
                )
              }
              disabled={acting}
            >
              <XCircle className="mr-2 h-4 w-4" />
              Mark Failed
            </Button>
          )}
          {actions.includes("rollback") && (
            <Button
              variant="danger"
              onClick={() =>
                performAction(() =>
                  api.rollbackDeployment(d.id, { performed_by: ACTOR_NAME })
                )
              }
              disabled={acting}
            >
              <RotateCcw className="mr-2 h-4 w-4" />
              Rollback
            </Button>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Details */}
        <Card title="Details">
          <dl className="space-y-3 text-sm">
            <DetailRow label="ID" value={d.id} mono />
            <DetailRow label="Service" value={d.service?.name ?? d.service_id} />
            <DetailRow
              label="Environment"
              value={d.environment?.name ?? d.environment_id}
            />
            <DetailRow label="Version" value={d.version} mono />
            <DetailRow label="Initiated By" value={d.initiated_by} />
            {d.approved_by && (
              <DetailRow label="Approved By" value={d.approved_by} />
            )}
            <DetailRow label="Created" value={formatDateTime(d.created_at)} />
            {d.started_at && (
              <DetailRow label="Started" value={formatDateTime(d.started_at)} />
            )}
            {d.completed_at && (
              <DetailRow
                label="Completed"
                value={formatDateTime(d.completed_at)}
              />
            )}
          </dl>
        </Card>

        {/* Audit Trail */}
        <Card title="Audit Trail">
          {d.audit_logs && d.audit_logs.length > 0 ? (
            <div className="space-y-4">
              {d.audit_logs.map((log, i) => (
                <div
                  key={log.id}
                  className="relative flex gap-4 pb-4 last:pb-0"
                >
                  {i < d.audit_logs!.length - 1 && (
                    <div className="absolute left-[11px] top-6 h-full w-px bg-border" />
                  )}
                  <div className="relative z-10 flex h-6 w-6 items-center justify-center rounded-full border border-border bg-card">
                    <div className="h-2 w-2 rounded-full bg-primary" />
                  </div>
                  <div className="flex-1">
                    <p className="text-sm font-medium capitalize">
                      {log.action}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      by {log.performed_by} — {timeAgo(log.created_at)}
                    </p>
                    {log.details && Object.keys(log.details).length > 0 && (
                      <pre className="mt-1 rounded bg-muted p-2 text-xs">
                        {JSON.stringify(log.details, null, 2)}
                      </pre>
                    )}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">No audit logs yet.</p>
          )}
        </Card>
      </div>
    </div>
  );
}

function DetailRow({
  label,
  value,
  mono,
}: {
  label: string;
  value: string;
  mono?: boolean;
}) {
  return (
    <div className="flex justify-between">
      <dt className="text-muted-foreground">{label}</dt>
      <dd className={mono ? "font-mono text-xs" : ""}>{value}</dd>
    </div>
  );
}

type ActionName = "approve" | "start" | "succeed" | "fail" | "rollback";

function getAvailableActions(status: DeploymentStatus): ActionName[] {
  const map: Record<DeploymentStatus, ActionName[]> = {
    pending: ["approve", "start"],
    approved: ["start"],
    in_progress: ["succeed", "fail"],
    success: ["rollback"],
    failed: [],
    rolled_back: [],
  };
  return map[status] ?? [];
}
