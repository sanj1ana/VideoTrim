/**
 * Tests for ResultPanel component.
 */
import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { ResultPanel } from "../ResultPanel";
import type { ProcessResult } from "../../types/api";

const mockResult: ProcessResult = {
  inputPath: "/test/input.mp4",
  outputPath: "/test/output.mp4",
  framesRemoved: 90,
  totalFrames: 900,
  actualPercentage: 10.0,
  strategyUsed: "distributed",
  seedUsed: 42,
};

describe("ResultPanel", () => {
  it("renders completion message", () => {
    render(<ResultPanel result={mockResult} />);

    expect(screen.getByText(/processing complete/i)).toBeInTheDocument();
  });

  it("displays frames removed", () => {
    render(<ResultPanel result={mockResult} />);

    expect(screen.getByText("90")).toBeInTheDocument();
  });

  it("displays actual percentage", () => {
    render(<ResultPanel result={mockResult} />);

    expect(screen.getByText("10%")).toBeInTheDocument();
  });

  it("displays strategy used", () => {
    render(<ResultPanel result={mockResult} />);

    expect(screen.getByText("distributed")).toBeInTheDocument();
  });

  it("displays seed used", () => {
    render(<ResultPanel result={mockResult} />);

    expect(screen.getByText("42")).toBeInTheDocument();
  });

  it("displays output path", () => {
    render(<ResultPanel result={mockResult} />);

    expect(screen.getByText("/test/output.mp4")).toBeInTheDocument();
  });
});
