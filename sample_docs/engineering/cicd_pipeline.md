# CI/CD Pipeline

An overview of how code goes from a pull request to production, and how to add your own build step.

## The pipeline at a glance

Every push and pull request runs through the same pipeline. The stages run in order, and a failure in any stage stops the rest.

1. **Lint and format** — style checks and static analysis.
2. **Build** — compile and package the service.
3. **Unit tests** — fast, isolated tests.
4. **Integration tests** — tests against real dependencies in a throwaway environment.
5. **Security scan** — dependency and container vulnerability checks.
6. **Publish** — push a versioned artifact and container image.
7. **Deploy** — automatic to staging; production is gated on approval.

A green pipeline on `main` produces a deployable artifact. Production deploys are triggered separately (see the deployment runbook).

## The config file

Pipeline behavior is defined in `.acme-ci.yml` at the repo root. Each stage is a named block with the commands it runs:

```yaml
stages:
  unit-tests:
    image: acme/build:latest
    commands:
      - make test
```

## Adding a build step

1. Open `.acme-ci.yml`.
2. Add a new stage block under `stages`, or add commands to an existing one.
3. Keep it fast. Slow steps make everyone's feedback loop worse.
4. Mark a stage `allow_failure: true` only while you're stabilizing it, never long-term.
5. Open a PR. The pipeline runs your change against itself, so you'll see it work.

## Conventions

- Keep secrets out of the config. Reference them from the secrets store by name.
- Cache dependencies to keep builds quick.
- Fail fast: put cheap checks (lint) before expensive ones (integration tests).
- Pin tool and image versions so builds are reproducible.

## When the pipeline is red

- Read the failing stage's logs before re-running. Flaky retries hide real problems.
- If a test is genuinely flaky, fix it or quarantine it with a ticket, don't just retry until green.
- Broken `main` is everyone's priority. Revert first, fix forward second.

Questions about pipeline internals go to the platform team.
