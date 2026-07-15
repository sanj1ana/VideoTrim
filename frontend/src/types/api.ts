/**
 * TypeScript types matching the backend API schemas.
 *
 * These types mirror the Pydantic models in backend/src/api/schemas.py.
 * Keep them in sync with the backend.
 */

export type Strategy = "distributed" | "random" | "uniform";

export interface ProcessFormData {
  inputPath: string;
  outputPath: string;
  removalPercentage: number;
  strategy: Strategy;
  seed: number | null;
  blockSize: number;
  minGap: number;
}

export interface ProcessResult {
  inputPath: string;
  outputPath: string;
  framesRemoved: number;
  totalFrames: number;
  actualPercentage: number;
  strategyUsed: string;
  seedUsed: number;
}

export type AppStatus = "idle" | "processing" | "completed" | "error";

export interface AppError {
  statusCode: number;
  errorCode: string;
  detail: string;
}
