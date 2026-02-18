import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import { formatDistanceToNow, format } from "date-fns";

/** Merge Tailwind classes without conflicts. */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Format an ISO date string as relative time (e.g., "2 minutes ago"). */
export function timeAgo(dateStr: string): string {
  return formatDistanceToNow(new Date(dateStr), { addSuffix: true });
}

/** Format an ISO date string as a readable date-time. */
export function formatDateTime(dateStr: string): string {
  return format(new Date(dateStr), "MMM d, yyyy HH:mm:ss");
}
