/**
 * Progress indicator component.
 *
 * Shows processing progress. No custom calculations —
 * reflects service progress only.
 */

interface ProgressIndicatorProps {
  status: string;
}

const STATUS_LABELS: Record<string, string> = {
  initializing: "Initializing...",
  analyzing_video: "Analyzing video...",
  planning: "Planning frame removal...",
  executing_ffmpeg: "Executing FFmpeg...",
  completed: "Processing complete!",
  failed: "Processing failed",
};

export function ProgressIndicator({ status }: ProgressIndicatorProps) {
  const label = STATUS_LABELS[status] || status;

  return (
    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
      <div className="flex items-center">
        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600 mr-3" />
        <span className="text-blue-800 font-medium">{label}</span>
      </div>
    </div>
  );
}
