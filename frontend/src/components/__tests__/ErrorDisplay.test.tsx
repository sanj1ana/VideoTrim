/**
 * Tests for ErrorDisplay component.
 */
import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { ErrorDisplay } from "../ErrorDisplay";

describe("ErrorDisplay", () => {
  it("renders error message", () => {
    render(
      <ErrorDisplay
        statusCode={400}
        errorCode="invalid_request"
        detail="Test error message"
        onDismiss={vi.fn()}
      />
    );

    expect(screen.getByText(/test error message/i)).toBeInTheDocument();
  });

  it("renders status code", () => {
    render(
      <ErrorDisplay
        statusCode={422}
        errorCode="analyzer_error"
        detail="Analysis failed"
        onDismiss={vi.fn()}
      />
    );

    expect(screen.getByText(/error 422/i)).toBeInTheDocument();
  });

  it("calls onDismiss when dismiss button clicked", () => {
    const onDismiss = vi.fn();
    render(
      <ErrorDisplay
        statusCode={500}
        errorCode="executor_error"
        detail="FFmpeg failed"
        onDismiss={onDismiss}
      />
    );

    fireEvent.click(screen.getByLabelText(/dismiss error/i));
    expect(onDismiss).toHaveBeenCalled();
  });
});
