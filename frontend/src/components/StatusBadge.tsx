import type { DeploymentStatus } from "@/types";
import { cn } from "@/lib/utils";

const STATUS_CONFIG: Record<
  DeploymentStatus,
  { label: string; className: string }
> = {
  pending: {
    label: "Pending",
    className: "bg-yellow-100 text-yellow-800 border-yellow-200",
  },
  approved: {
    label: "Approved",
    className: "bg-blue-100 text-blue-800 border-blue-200",
  },
  in_progress: {
    label: "In Progress",
    className: "bg-indigo-100 text-indigo-800 border-indigo-200",
  },
  success: {
    label: "Success",
    className: "bg-green-100 text-green-800 border-green-200",
  },
  failed: {
    label: "Failed",
    className: "bg-red-100 text-red-800 border-red-200",
  },
  rolled_back: {
    label: "Rolled Back",
    className: "bg-orange-100 text-orange-800 border-orange-200",
  },
};

interface StatusBadgeProps {
  status: DeploymentStatus;
  className?: string;
}

export function StatusBadge({ status, className }: StatusBadgeProps) {
  const config = STATUS_CONFIG[status] ?? {
    label: status,
    className: "bg-gray-100 text-gray-800 border-gray-200",
  };

  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium",
        config.className,
        className
      )}
    >
      {config.label}
    </span>
  );
}
