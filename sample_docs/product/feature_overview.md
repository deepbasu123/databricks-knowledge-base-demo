# Acme Feature Overview

A tour of the major features in the Acme platform and what each one is for.

## Workflow builder

The heart of Acme. A visual canvas where you drag and connect steps to automate a process. Each step is a trigger, an action, or a piece of logic.

- **Triggers** start a workflow: a schedule, an incoming webhook, a form submission, or an event from a connected app.
- **Actions** do the work: send a message, create a record, call an API, transform data.
- **Logic** controls the flow: branches, loops, filters, and delays.

You can build most workflows without code, and drop into a code step when you need custom logic.

## Connectors

Acme ships with a library of pre-built connectors to common tools: email, chat, CRMs, ticketing systems, spreadsheets, and databases. Each connector handles authentication and exposes that tool's actions and triggers. If a tool isn't covered, the generic HTTP connector can talk to any REST API.

## Templates

Pre-built workflows for common use cases, so you don't start from a blank canvas. Browse the template gallery, pick one close to your need, and customize it. Teams can also save their own workflows as private templates.

## Monitoring and run history

Every run is recorded. The run history shows what happened step by step, including inputs, outputs, and any errors. You can replay a failed run after fixing the cause, and set up alerts so you hear about failures right away.

## Collaboration

- Shared workspaces with role-based access
- Version history on workflows, so you can see changes and revert
- Comments on workflows for team discussion

## Data transformation

Built-in tools to reshape data as it moves: map fields, format dates, filter lists, and combine data from multiple steps. For heavy lifting, the code step supports custom scripts.

## Governance

Admin controls for larger organizations: SSO, audit logs of who changed what, and environment separation so you can promote workflows from test to production safely.

## What's next

The roadmap is published in-app under **What's New**. Recent themes include richer error handling, more connectors, and reusable sub-workflows.

For details on any feature, see the documentation at `https://docs.example.com`.
