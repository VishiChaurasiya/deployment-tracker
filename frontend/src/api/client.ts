/**
 * Typed API client.
 *
 * Uses the Vite proxy (/api -> backend) so no CORS issues in development.
 * Every method returns typed data or throws with the structured error format.
 */

import axios, { AxiosError } from "axios";
import type {
  Service,
  Environment,
  Deployment,
  AuditLog,
  CreateServicePayload,
  CreateDeploymentPayload,
  ActionPayload,
  CompletePayload,
  HealthStatus,
  ApiError,
} from "@/types";

const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

function extractError(err: unknown): string {
  if (err instanceof AxiosError && err.response?.data) {
    const data = err.response.data as ApiError;
    return data.error?.message || "An unexpected error occurred";
  }
  return "Network error — is the backend running?";
}

// --- Health ---

export async function getHealth(): Promise<HealthStatus> {
  const { data } = await api.get<HealthStatus>("/health");
  return data;
}

// --- Services ---

export async function listServices(): Promise<Service[]> {
  const { data } = await api.get<Service[]>("/services");
  return data;
}

export async function getService(id: string): Promise<Service> {
  const { data } = await api.get<Service>(`/services/${id}`);
  return data;
}

export async function createService(
  payload: CreateServicePayload
): Promise<Service> {
  const { data } = await api.post<Service>("/services", payload);
  return data;
}

// --- Environments ---

export async function listEnvironments(): Promise<Environment[]> {
  const { data } = await api.get<Environment[]>("/environments");
  return data;
}

// --- Deployments ---

export async function listDeployments(params?: {
  service_id?: string;
  environment_id?: string;
  status?: string;
}): Promise<Deployment[]> {
  const { data } = await api.get<Deployment[]>("/deployments", { params });
  return data;
}

export async function getDeployment(id: string): Promise<Deployment> {
  const { data } = await api.get<Deployment>(`/deployments/${id}`);
  return data;
}

export async function createDeployment(
  payload: CreateDeploymentPayload
): Promise<Deployment> {
  const { data } = await api.post<Deployment>("/deployments", payload);
  return data;
}

export async function approveDeployment(
  id: string,
  payload: ActionPayload
): Promise<Deployment> {
  const { data } = await api.post<Deployment>(
    `/deployments/${id}/approve`,
    payload
  );
  return data;
}

export async function startDeployment(
  id: string,
  payload: ActionPayload
): Promise<Deployment> {
  const { data } = await api.post<Deployment>(
    `/deployments/${id}/start`,
    payload
  );
  return data;
}

export async function completeDeployment(
  id: string,
  payload: CompletePayload
): Promise<Deployment> {
  const { data } = await api.post<Deployment>(
    `/deployments/${id}/complete`,
    payload
  );
  return data;
}

export async function rollbackDeployment(
  id: string,
  payload: ActionPayload
): Promise<Deployment> {
  const { data } = await api.post<Deployment>(
    `/deployments/${id}/rollback`,
    payload
  );
  return data;
}

export async function getTimeline(
  limit: number = 20
): Promise<AuditLog[]> {
  const { data } = await api.get<AuditLog[]>("/deployments/timeline", {
    params: { limit },
  });
  return data;
}

export { extractError };
