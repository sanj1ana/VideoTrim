/**
 * Tests for ProgressIndicator component.
 */
import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { ProgressIndicator } from "../ProgressIndicator";

describe("ProgressIndicator", () => {
  it("renders analyzing status", () => {
    render(<ProgressIndicator status="analyzing_video" />);

    expect(screen.getByText(/analyzing video/i)).toBeInTheDocument();
  });

  it("renders planning status", () => {
    render(<ProgressIndicator status="planning" />);

    expect(screen.getByText(/planning frame removal/i)).toBeInTheDocument();
  });

  it("renders executing status", () => {
    render(<ProgressIndicator status="executing_ffmpeg" />);

    expect(screen.getByText(/executing ffmpeg/i)).toBeInTheDocument();
  });

  it("renders completed status", () => {
    render(<ProgressIndicator status="completed" />);

    expect(screen.getByText(/processing complete/i)).toBeInTheDocument();
  });
});
