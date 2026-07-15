/**
 * Tests for ProcessForm component.
 */
import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { ProcessForm } from "../ProcessForm";

describe("ProcessForm", () => {
  it("renders all form fields", () => {
    render(<ProcessForm onSubmit={vi.fn()} isProcessing={false} />);

    expect(screen.getByLabelText(/input video/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/output video/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/removal percentage/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/strategy/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /process video/i })).toBeInTheDocument();
  });

  it("renders advanced settings toggle", () => {
    render(<ProcessForm onSubmit={vi.fn()} isProcessing={false} />);

    expect(screen.getByText(/advanced settings/i)).toBeInTheDocument();
  });

  it("shows advanced settings when clicked", () => {
    render(<ProcessForm onSubmit={vi.fn()} isProcessing={false} />);

    fireEvent.click(screen.getByText(/advanced settings/i));

    expect(screen.getByLabelText(/seed/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/block size/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/min gap/i)).toBeInTheDocument();
  });

  it("disables submit button when inputs are empty", () => {
    render(<ProcessForm onSubmit={vi.fn()} isProcessing={false} />);

    const button = screen.getByRole("button", { name: /process video/i });
    expect(button).toBeDisabled();
  });

  it("enables submit button when inputs are valid", () => {
    render(<ProcessForm onSubmit={vi.fn()} isProcessing={false} />);

    fireEvent.change(screen.getByLabelText(/input video/i), {
      target: { value: "/test/input.mp4" },
    });
    fireEvent.change(screen.getByLabelText(/output video/i), {
      target: { value: "/test/output.mp4" },
    });

    const button = screen.getByRole("button", { name: /process video/i });
    expect(button).not.toBeDisabled();
  });

  it("disables form when processing", () => {
    render(<ProcessForm onSubmit={vi.fn()} isProcessing={true} />);

    expect(screen.getByLabelText(/input video/i)).toBeDisabled();
    expect(screen.getByLabelText(/output video/i)).toBeDisabled();
    expect(screen.getByRole("button", { name: /processing/i })).toBeDisabled();
  });

  it("calls onSubmit with form data", () => {
    const onSubmit = vi.fn();
    render(<ProcessForm onSubmit={onSubmit} isProcessing={false} />);

    fireEvent.change(screen.getByLabelText(/input video/i), {
      target: { value: "/test/input.mp4" },
    });
    fireEvent.change(screen.getByLabelText(/output video/i), {
      target: { value: "/test/output.mp4" },
    });
    fireEvent.click(screen.getByRole("button", { name: /process video/i }));

    expect(onSubmit).toHaveBeenCalledWith({
      inputPath: "/test/input.mp4",
      outputPath: "/test/output.mp4",
      removalPercentage: 10,
      strategy: "distributed",
      seed: null,
      blockSize: 30,
      minGap: 1,
    });
  });

  it("renders strategy options", () => {
    render(<ProcessForm onSubmit={vi.fn()} isProcessing={false} />);

    const select = screen.getByLabelText(/strategy/i);
    expect(select).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "distributed" })).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "random" })).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "uniform" })).toBeInTheDocument();
  });
});
