/**
 * Main application component.
 *
 * Orchestrates UI components and communicates with the REST API.
 * Contains ZERO business logic — only UI state and API calls.
 */

import { useState } from "react";
import { ErrorDisplay } from "./components/ErrorDisplay";
import { ProcessForm } from "./components/ProcessForm";
import { ProgressIndicator } from "./components/ProgressIndicator";
import { ResultPanel } from "./components/ResultPanel";
import { ApiRequestError, processVideo } from "./services/api";
import type { AppError, AppStatus, ProcessFormData, ProcessResult } from "./types/api";

function App() {
  const [status, setStatus] = useState<AppStatus>("idle");
  const [result, setResult] = useState<ProcessResult | null>(null);
  const [error, setError] = useState<AppError | null>(null);
  const [processingStatus, setProcessingStatus] = useState<string>("");

  const handleSubmit = async (data: ProcessFormData) => {
    setStatus("processing");
    setResult(null);
    setError(null);
    setProcessingStatus("initializing");

    // Simulate progress stages (since API is synchronous)
    const progressTimer = setTimeout(() => setProcessingStatus("analyzing_video"), 500);
    const planningTimer = setTimeout(() => setProcessingStatus("planning"), 2000);
    const execTimer = setTimeout(() => setProcessingStatus("executing_ffmpeg"), 4000);

    try {
      const response = await processVideo({
        input_path: data.inputPath,
        output_path: data.outputPath,
        removal_percentage: data.removalPercentage,
        strategy: data.strategy,
        seed: data.seed,
        block_size: data.blockSize,
        min_gap: data.minGap,
      });

      clearTimeout(progressTimer);
      clearTimeout(planningTimer);
      clearTimeout(execTimer);

      setResult({
        inputPath: response.input_path,
        outputPath: response.output_path,
        framesRemoved: response.frames_removed,
        totalFrames: response.total_frames,
        actualPercentage: response.actual_percentage,
        strategyUsed: response.strategy_used,
        seedUsed: response.seed_used,
      });
      setStatus("completed");
    } catch (err) {
      clearTimeout(progressTimer);
      clearTimeout(planningTimer);
      clearTimeout(execTimer);

      if (err instanceof ApiRequestError) {
        setError({
          statusCode: err.statusCode,
          errorCode: err.errorCode,
          detail: err.detail,
        });
      } else {
        setError({
          statusCode: 0,
          errorCode: "network_error",
          detail: "Failed to connect to the server. Is the backend running?",
        });
      }
      setStatus("error");
    }
  };

  const handleDismissError = () => {
    setError(null);
    setStatus("idle");
  };

  return (
    <div className="min-h-screen bg-gray-100 py-8">
      <div className="max-w-2xl mx-auto px-4">
        <h1 className="text-3xl font-bold text-gray-900 mb-8 text-center">
          Video Trimmer
        </h1>

        <div className="bg-white rounded-lg shadow-md p-6 space-y-6">
          <ProcessForm onSubmit={handleSubmit} isProcessing={status === "processing"} />

          {status === "processing" && <ProgressIndicator status={processingStatus} />}

          {error && (
            <ErrorDisplay
              statusCode={error.statusCode}
              errorCode={error.errorCode}
              detail={error.detail}
              onDismiss={handleDismissError}
            />
          )}

          {result && status === "completed" && <ResultPanel result={result} />}
        </div>
      </div>
    </div>
  );
}

export default App;
