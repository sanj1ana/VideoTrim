/**
 * Error display component.
 *
 * Shows API errors in a user-friendly format.
 * No business logic — only presentation.
 */

interface ErrorDisplayProps {
  statusCode: number;
  errorCode: string;
  detail: string;
  onDismiss: () => void;
}

export function ErrorDisplay({ statusCode, errorCode, detail, onDismiss }: ErrorDisplayProps) {
  return (
    <div className="bg-red-50 border border-red-200 rounded-lg p-4">
      <div className="flex items-start justify-between">
        <div className="flex items-center">
          <span className="text-red-500 text-xl mr-3">⚠</span>
          <div>
            <h3 className="text-red-800 font-medium">Error {statusCode}</h3>
            <p className="text-red-700 text-sm mt-1">{detail}</p>
          </div>
        </div>
        <button
          onClick={onDismiss}
          className="text-red-400 hover:text-red-600 ml-4"
          aria-label="Dismiss error"
        >
          ✕
        </button>
      </div>
    </div>
  );
}
