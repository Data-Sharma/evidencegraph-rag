# Schema Migration Procedure

A release acquires a PostgreSQL advisory lock before applying migrations. The
migration command waits at most 30 seconds for that lock and exits without
changing the schema if the lock is unavailable. A release is blocked until the
migration command exits successfully.

Migrations are forward-only in production. Destructive column removal requires
one release that stops writing the column and a later release that removes it.
Rollback means returning the application code to the previous revision; it does
not automatically reverse an already applied migration.

The migration lock and the worker readiness check are separate gates. Passing
one does not establish that the other has passed.
