/**
 * TypeScript types matching the backend API schemas.
 * These are the single source of truth for frontend data shapes.
 */

export type DeploymentStatus =
  | "pending"
  | "approved"
  | "in_progress"
  | "success"
  | "failed"
  | "rolled_back";

export interface Service {
  id: string;
  name: string;
  description: string | null;
  repository_url: string | null;
  created_at: string;
  updated_at: string;
}

export interface Environment {
  id: string;
  name: string;
  promotion_order: number;
  requires_approval: boolean;
  created_at: string;
}

export interface Deployment {
  id: string;
  service_id: string;
  environment_id: string;
  version: string;
  status: DeploymentStatus;
  initiated_by: string;
  approved_by: string | null;
  started_at: string | null;
  completed_at: string | null;
  rollback_of_id: string | null;
  metadata_json: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
  service?: { id: string; name: string };
  environment?: { id: string; name: string; promotion_order: number };
  audit_logs?: AuditLog[];
}

export interface AuditLog {
  id: string;
  deployment_id: string;
  action: string;
  performed_by: string;
  details: Record<string, unknown> | null;
  created_at: string;
}

export interface CreateServicePayload {
  name: string;
  description?: string;
  repository_url?: string;
}

export interface CreateDeploymentPayload {
  service_id: string;
  environment_id: string;
  version: string;
  initiated_by: string;
  metadata_json?: Record<string, unknown>;
}

export interface ActionPayload {
  performed_by: string;
}

export interface CompletePayload {
  performed_by: string;
  success: boolean;
}

export interface ApiError {
  error: {
    code: string;
    message: string;
    details: Record<string, unknown>;
  };
}

export interface HealthStatus {
  status: "healthy" | "degraded";
  checks: {
    database: "connected" | "disconnected";
  };
}
