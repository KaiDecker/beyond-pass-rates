# Security

The Gradio form accepts pasted Python text up to 64 KiB and 1,200 lines. The framework upload limit is 64 KiB. The web app provides a text box for code and reserves project-wide analysis for the local CLI. Treat a public Space as a shared service and use the local CLI for private material.

The web scorer writes one temporary input and runs pinned AST-Grep and scb-check in a child process. Analysis parses source as text and syntax trees. The worker receives a small environment allowlist and uses fresh temporary storage. It has a 20-second wall deadline. On Linux, CPU, address space, regular-file size and core dumps are limited, and a wall timeout terminates the process group. The scorer queue runs one job at a time. Public hosting should use a dedicated CPU Space with an empty secrets store and a platform-level request limit. Parser isolation here is process-level.

Report a suspected security issue through GitHub's private vulnerability reporting for this repository when available.
