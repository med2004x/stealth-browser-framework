# System Design

## Profiles

Each browser profile defines:

- user agent
- viewport
- locale
- timezone

## Session Pool

The pool has a fixed capacity and marks sessions as active or released. New sessions are rejected when capacity is exhausted.

## Actions

The framework supports simple generic actions such as `capture_text` and `close`. The transport backend decides how those actions are executed.
