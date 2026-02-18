import { useAsync } from "@/hooks/useAsync";
import * as api from "@/api/client";
import { Card } from "@/components/Card";
import { StatusBadge } from "@/components/StatusBadge";
import { Spinner } from "@/components/Spinner";
import { ErrorAlert } from "@/components/ErrorAlert";
import { EmptyState } from "@/components/EmptyState";
import { Link } from "react-router-dom";
import type { Environment, Deployment, Service } from "@/types";

export function Environments() {
  const environments = useAsync(() => api.listEnvironments(), []);
  const services = useAsync(() => api.listServices(), []);
  const deployments = useAsync(() => api.listDeployments(), []);

  if (environments.loading || services.loading || deployments.loading)
    return <Spinner />;
  if (environments.error)
    return (
      <ErrorAlert message={environments.error} onRetry={environments.refetch} />
    );

  const envs = environments.data ?? [];
  const svcs = services.data ?? [];
  const allDeploys = deployments.data ?? [];

  function getLatestDeploy(
    serviceId: string,
    envId: string
  ): Deployment | undefined {
    return allDeploys.find(
      (d) => d.service_id === serviceId && d.environment_id === envId
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Environments</h1>
        <p className="text-muted-foreground">
          Current deployment status across all services and environments
        </p>
      </div>

      {envs.length === 0 ? (
        <EmptyState
          title="No environments configured"
          description="Run the seed command to create environments."
        />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border">
                <th className="pb-3 text-left font-medium text-muted-foreground">
                  Service
                </th>
                {envs.map((env) => (
                  <th
                    key={env.id}
                    className="pb-3 text-center font-medium text-muted-foreground capitalize"
                  >
                    {env.name}
                    {env.requires_approval && (
                      <span className="ml-1 text-xs text-yellow-600">*</span>
                    )}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {svcs.length === 0 ? (
                <tr>
                  <td
                    colSpan={envs.length + 1}
                    className="py-8 text-center text-muted-foreground"
                  >
                    No services yet. Add services to see the deployment matrix.
                  </td>
                </tr>
              ) : (
                svcs.map((svc) => (
                  <tr key={svc.id} className="border-b border-border last:border-0">
                    <td className="py-3">
                      <Link
                        to={`/services/${svc.id}`}
                        className="font-medium hover:text-primary"
                      >
                        {svc.name}
                      </Link>
                    </td>
                    {envs.map((env) => {
                      const deploy = getLatestDeploy(svc.id, env.id);
                      return (
                        <td key={env.id} className="py-3 text-center">
                          {deploy ? (
                            <Link to={`/deployments/${deploy.id}`}>
                              <div className="inline-flex flex-col items-center gap-1">
                                <span className="text-xs font-mono">
                                  v{deploy.version}
                                </span>
                                <StatusBadge status={deploy.status} />
                              </div>
                            </Link>
                          ) : (
                            <span className="text-xs text-muted-foreground">
                              —
                            </span>
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))
              )}
            </tbody>
          </table>
          <p className="mt-2 text-xs text-muted-foreground">
            * Requires approval before deployment can start
          </p>
        </div>
      )}
    </div>
  );
}
