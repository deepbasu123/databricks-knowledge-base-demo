# Integrating with Acme

How to connect your own systems to Acme using the REST API and webhooks.

## Authentication

All API requests use an API key. Generate one in **Settings > API Keys**. Treat it like a password and send it as a bearer token:

```
Authorization: Bearer acme_sk_xxxxxxxx
```

Keys are scoped to a workspace. Rotate them regularly and revoke any that leak.

## Calling the API

The base URL is `https://api.example.com/v1`. Requests and responses are JSON. For example, to trigger a workflow:

```
POST https://api.example.com/v1/workflows/{id}/run
Content-Type: application/json

{
  "input": { "order_id": "12345" }
}
```

A successful call returns a run ID you can use to check status:

```
GET https://api.example.com/v1/runs/{run_id}
```

## Webhooks

Webhooks let Acme notify your systems when something happens, instead of you polling.

1. In your workflow, add a **Webhook** action pointing at your endpoint.
2. Acme sends a POST with a JSON payload when that step runs.
3. Respond with a `2xx` status quickly. Acme retries failed deliveries with backoff.

### Verifying webhook signatures

Every webhook includes an `X-Acme-Signature` header. Verify it so you know the request really came from Acme:

1. Take the raw request body.
2. Compute an HMAC using your webhook signing secret.
3. Compare it to the header value. Reject the request if they don't match.

## Rate limits

The API is rate limited per workspace. When you exceed the limit you get a `429` with a `Retry-After` header. Back off and retry; don't hammer the endpoint.

## Pagination

List endpoints return results in pages. Follow the `next_cursor` field in the response to fetch the next page until it's empty.

## Errors

Errors return a standard shape with an HTTP status, an error `code`, and a human-readable `message`. Handle `4xx` as something you sent wrong, and `5xx` as something to retry.

## Tips

- Build against the test workspace before pointing at production.
- Log run IDs so you can trace issues end to end.
- Keep payloads small; pass identifiers and look up details rather than sending everything inline.

Full reference docs live at `https://docs.example.com/api`.
