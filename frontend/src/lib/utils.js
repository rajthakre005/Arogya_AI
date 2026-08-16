import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

/**
 * Merge Tailwind CSS classes intelligently
 */
export function cn(...inputs) {
  return twMerge(clsx(inputs));
}
