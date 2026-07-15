/**
 * Result panel component.
 *
 * Displays processing results after successful execution.
 * No business logic — only presentation.
 */

import type { ProcessResult } from "../types/api";

interface ResultPanelProps {
  result: ProcessResult;
}

export function ResultPanel({ result }: ResultPanelProps) {
  return (
    <div className="bg-green-50 border border-green-200 rounded-lg p-4">
      <h3 className="text-green-800 font-medium mb-3">Processing Complete</h3>
      <div className="grid grid-cols-2 gap-2 text-sm">
        <div className="text-green-700">Frames Removed:</div>
        <div className="text-green-900 font-medium">{result.framesRemoved}</div>

        <div className="text-green-700">Actual Percentage:</div>
        <div className="text-green-900 font-medium">{result.actualPercentage}%</div>

        <div className="text-green-700">Strategy Used:</div>
        <div className="text-green-900 font-medium">{result.strategyUsed}</div>

        <div className="text-green-700">Seed Used:</div>
        <div className="text-green-900 font-medium">{result.seedUsed}</div>

        <div className="text-green-700">Output File:</div>
        <div className="text-green-900 font-medium break-all">{result.outputPath}</div>
      </div>
    </div>
  );
}
