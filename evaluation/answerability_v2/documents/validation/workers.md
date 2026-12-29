# Validation worker policy

The extraction worker retries a failed job at most three times.
Jobs remain queued while the worker consumer is offline.
The service provides no published maximum request throughput.
