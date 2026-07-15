/**
 * API client for the Video Trimmer backend.
 *
 * All communication with the backend goes through this module.
 * No business logic lives here — only HTTP request/response handling.
 */

const API_BASE = "http://localhost:8000";

export interface ProcessRequest {
  input_path: string;
  output_path: string;
  removal_percentage: number;
  strategy?: string;
  seed?: number | null;
  block_size?: number;
  min_gap?: number;
}

export interface ProcessResponse {
  input_path: string;
  output_path: string;
  frames_removed: number;
  total_frames: number;
  actual_percentage: number;
  strategy_used: string;
  seed_used: number;
}

export interface HealthResponse {
  status: string;
}

export interface VersionResponse {
  version: string;
}

export interface ApiError {
  error: string;
  detail: string;
}

/**
 * Custom error class for API errors.
 */
export class ApiRequestError extends Error {
  public readonly statusCode: number;
  public readonly errorCode: string;
  public readonly detail: string;

  constructor(statusCode: number, errorCode: string, detail: string) {
    super(detail);
    this.name = "ApiRequestError";
    this.statusCode = statusCode;
    this.errorCode = errorCode;
    this.detail = detail;
  }
}

/**
 * Call the health endpoint.
 */
export async function getHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/health`);
  if (!response.ok) {
    throw new ApiRequestError(response.status, "health_error", "Health check failed");
  }
  return response.json();
}

/**
 * Call the version endpoint.
 */
export async function getVersion(): Promise<VersionResponse> {
  const response = await fetch(`${API_BASE}/version`);
  if (!response.ok) {
    throw new ApiRequestError(response.status, "version_error", "Version check failed");
  }
  return response.json();
}

/**
 * Call the process endpoint.
 */
export async function processVideo(request: ProcessRequest): Promise<ProcessResponse> {
  const response = await fetch(`${API_BASE}/process`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const errorBody: ApiError = await response.json();
    throw new ApiRequestError(response.status, errorBody.error, errorBody.detail);
  }

  return response.json();
}
