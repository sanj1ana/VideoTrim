/**
 * Application-wide type definitions.
 *
 * This file exports all shared types used across the frontend application.
 * Keep types organized by domain and add JSDoc comments for clarity.
 */

// Example: Video file metadata
export interface VideoFile {
  id: string;
  name: string;
  path: string;
  duration: number;
  size: number;
  format: string;
}

// Example: Processing status
export type ProcessingStatus = "idle" | "processing" | "completed" | "error";

// Example: API response wrapper
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
}
