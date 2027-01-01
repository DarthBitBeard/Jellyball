Multi-View works again with ffmpeg 9.1, which rejects the
`-thread_queue_size` input option the multiview command used to pass and
killed the run before it produced segments. The option is gone; it only
sized the input packet queue.
