# Architecture

The framework is composed of:

- profile loader for fingerprint and viewport config
- backend transport abstraction with mock and Playwright implementations
- session pool for bounded concurrency
- FastAPI control surface for session lifecycle and action execution

The mock backend keeps validation reliable in CI and local Docker runs while the Playwright backend preserves the real browser contract for extension.
