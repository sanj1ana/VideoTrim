/**
 * Process form component.
 *
 * Main form for configuring video processing.
 * Forwards all requests to the REST API — no business logic.
 */

import { useState } from "react";
import type { ProcessFormData, Strategy } from "../types/api";

interface ProcessFormProps {
  onSubmit: (data: ProcessFormData) => void;
  isProcessing: boolean;
}

const STRATEGIES: Strategy[] = ["distributed", "random", "uniform"];

export function ProcessForm({ onSubmit, isProcessing }: ProcessFormProps) {
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [inputPath, setInputPath] = useState("");
  const [outputPath, setOutputPath] = useState("");
  const [removalPercentage, setRemovalPercentage] = useState(10);
  const [strategy, setStrategy] = useState<Strategy>("distributed");
  const [seed, setSeed] = useState<string>("");
  const [blockSize, setBlockSize] = useState(30);
  const [minGap, setMinGap] = useState(1);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({
      inputPath,
      outputPath,
      removalPercentage,
      strategy,
      seed: seed === "" ? null : Number(seed),
      blockSize,
      minGap,
    });
  };

  const isValid = inputPath.trim() !== "" && outputPath.trim() !== "" && removalPercentage > 0 && removalPercentage <= 50;

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {/* Input Path */}
      <div>
        <label htmlFor="inputPath" className="block text-sm font-medium text-gray-700 mb-1">
          Input Video
        </label>
        <input
          id="inputPath"
          type="text"
          value={inputPath}
          onChange={(e) => setInputPath(e.target.value)}
          placeholder="/path/to/input.mp4"
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          disabled={isProcessing}
        />
      </div>

      {/* Output Path */}
      <div>
        <label htmlFor="outputPath" className="block text-sm font-medium text-gray-700 mb-1">
          Output Video
        </label>
        <input
          id="outputPath"
          type="text"
          value={outputPath}
          onChange={(e) => setOutputPath(e.target.value)}
          placeholder="/path/to/output.mp4"
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          disabled={isProcessing}
        />
      </div>

      {/* Removal Percentage */}
      <div>
        <label htmlFor="percentage" className="block text-sm font-medium text-gray-700 mb-1">
          Removal Percentage: {removalPercentage}%
        </label>
        <div className="flex items-center gap-4">
          <input
            id="percentage"
            type="range"
            min="1"
            max="50"
            value={removalPercentage}
            onChange={(e) => setRemovalPercentage(Number(e.target.value))}
            className="flex-1"
            disabled={isProcessing}
          />
          <input
            type="number"
            min="1"
            max="50"
            value={removalPercentage}
            onChange={(e) => {
              const val = Number(e.target.value);
              if (val >= 1 && val <= 50) setRemovalPercentage(val);
            }}
            className="w-20 px-2 py-1 border border-gray-300 rounded-md text-center"
            disabled={isProcessing}
          />
        </div>
      </div>

      {/* Strategy */}
      <div>
        <label htmlFor="strategy" className="block text-sm font-medium text-gray-700 mb-1">
          Strategy
        </label>
        <select
          id="strategy"
          value={strategy}
          onChange={(e) => setStrategy(e.target.value as Strategy)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          disabled={isProcessing}
        >
          {STRATEGIES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      {/* Advanced Settings */}
      <div className="border border-gray-200 rounded-md">
        <button
          type="button"
          onClick={() => setShowAdvanced(!showAdvanced)}
          className="w-full px-4 py-2 text-left text-sm font-medium text-gray-700 hover:bg-gray-50 flex justify-between items-center"
        >
          Advanced Settings
          <span>{showAdvanced ? "▲" : "▼"}</span>
        </button>
        {showAdvanced && (
          <div className="px-4 pb-4 space-y-3 border-t border-gray-200 pt-3">
            <div>
              <label htmlFor="seed" className="block text-sm text-gray-600 mb-1">
                Seed (empty for random)
              </label>
              <input
                id="seed"
                type="number"
                min="0"
                value={seed}
                onChange={(e) => setSeed(e.target.value)}
                placeholder="Random"
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
                disabled={isProcessing}
              />
            </div>
            <div>
              <label htmlFor="blockSize" className="block text-sm text-gray-600 mb-1">
                Block Size
              </label>
              <input
                id="blockSize"
                type="number"
                min="1"
                value={blockSize}
                onChange={(e) => setBlockSize(Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
                disabled={isProcessing}
              />
            </div>
            <div>
              <label htmlFor="minGap" className="block text-sm text-gray-600 mb-1">
                Min Gap
              </label>
              <input
                id="minGap"
                type="number"
                min="0"
                value={minGap}
                onChange={(e) => setMinGap(Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
                disabled={isProcessing}
              />
            </div>
          </div>
        )}
      </div>

      {/* Process Button */}
      <button
        type="submit"
        disabled={!isValid || isProcessing}
        className={`w-full py-3 px-4 rounded-md font-medium text-white transition-colors ${
          !isValid || isProcessing
            ? "bg-gray-400 cursor-not-allowed"
            : "bg-blue-600 hover:bg-blue-700"
        }`}
      >
        {isProcessing ? "Processing..." : "Process Video"}
      </button>
    </form>
  );
}
