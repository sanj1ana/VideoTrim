# ADR-003: Video Engine Selection

## Status

Accepted

## Context

The Video Trimmer application requires a video engine that can:
- Decode and encode video files
- Extract and manipulate video frames
- Support multiple video formats
- Provide high performance
- Be reliable and well-maintained

The video engine will be used for video analysis, frame planning, and encoding.

## Decision

We have decided to use **FFmpeg** as the video engine.

## Consequences

### Positive

- **FFmpeg**:
  - Industry standard for video processing
  - Supports virtually all video formats
  - High performance and optimization
  - Extensive documentation and community
  - Command-line interface for easy integration
  - Well-tested and stable
  - Cross-platform support

### Negative

- FFmpeg is a large dependency
- Command-line interface requires process spawning
- Error handling can be complex
- Configuration can be overwhelming

### Risks

- FFmpeg installation required on target systems
- Version compatibility issues
- Error parsing complexity

### Mitigations

- Document FFmpeg installation requirements
- Pin FFmpeg version in documentation
- Implement robust error parsing
- Provide helpful error messages

## Alternatives Considered

### OpenCV

- **Pros**: Python-native, good for image processing
- **Cons**: Limited video encoding capabilities, slower for video operations
- **Rejection Reason**: Not optimal for video encoding/decoding

### MoviePy

- **Pros**: Python wrapper for FFmpeg, easy to use
- **Cons**: Limited control, performance overhead, less maintained
- **Rejection Reason**: Limited control and performance concerns

### PyAV

- **Pros**: Python bindings for FFmpeg, good performance
- **Cons**: Complex API, limited documentation, potential stability issues
- **Rejection Reason**: Complexity and documentation concerns

### GStreamer

- **Pros**: Powerful pipeline architecture, good for streaming
- **Cons**: Complex setup, steep learning curve, less common for file processing
- **Rejection Reason**: Complexity and use case mismatch

## Implementation Notes

### Integration Approach

FFmpeg will be integrated as an external process:
- Spawn FFmpeg processes for video operations
- Parse FFmpeg output for progress and errors
- Use FFmpeg command-line interface
- Handle process lifecycle management

### Key Operations

1. **Video Analysis**: Extract metadata, frame information
2. **Frame Extraction**: Extract individual frames for processing
3. **Video Encoding**: Combine frames into output video
4. **Format Conversion**: Convert between video formats

### Error Handling

- Parse FFmpeg stderr output
- Categorize errors (format, codec, permission, etc.)
- Provide user-friendly error messages
- Log detailed error information

## Related Decisions

- [ADR-001: Frontend Technology Selection](ADR-001-frontend.md)
- [ADR-002: Backend Technology Selection](ADR-002-backend.md)

## References

- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
- [FFmpeg Wiki](https://trac.ffmpeg.org/)
- [FFmpeg Commands](https://ffmpeg.org/ffmpeg.html)
