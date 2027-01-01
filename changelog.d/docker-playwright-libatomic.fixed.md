The Docker image builds again with Playwright 1.65 and newer. Its bundled
node driver needs `libatomic.so.1`, which the slim base image does not
carry, so `libatomic1` is now installed alongside curl and ffmpeg.
