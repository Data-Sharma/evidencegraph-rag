# Test job idempotency

If a job request uses an idempotency key that has already been processed, the service returns the previous result without running the task again.
