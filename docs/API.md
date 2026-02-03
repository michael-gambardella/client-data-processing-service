# API Reference

## Authentication

All endpoints except `/health` require an API key in the header:

```
X-API-Key: <read-key-or-write-key>
```

- **Read key**: allows `GET /clients` and `GET /clients/{id}`.
- **Write key**: allows all of the above plus `POST /clients` and `PUT /clients/{id}/status`.

Missing or invalid key returns `401` or `403`.

## Endpoints

### GET /health

No auth. Returns `{"status": "ok"}`.

### POST /clients

Create a client. Body (JSON):

- `external_id` (string, required): 1–64 chars, alphanumeric, hyphen, underscore.
- `name` (string, required): 1–255 chars.
- `email` (string, required): valid email.
- `status` (string, optional): `"active"` \| `"inactive"` \| `"pending"` (default `"pending"`).
- `plan_type` (string, optional): max 64 chars.
- `notes` (string, optional): max 2000 chars.

Returns `201` and the created client (with `id`, `created_at`, `updated_at`).  
`409` if `external_id` already exists.  
`422` on validation error.

### GET /clients/{client_id}

Return one client by UUID.  
`404` if not found or soft-deleted.

### GET /clients

List clients (excluding soft-deleted). Query params:

- `status` (optional): filter by `active` \| `inactive` \| `pending`.
- `limit` (optional, default 100, max 500).
- `offset` (optional, default 0).

### PUT /clients/{client_id}/status

Update only the status. Body: `{"status": "active"|"inactive"|"pending"}`.  
Returns the updated client.  
`404` if not found.

## Errors

- `401 Unauthorized`: missing `X-API-Key`.
- `403 Forbidden`: invalid key or insufficient role (e.g. read key on POST).
- `404 Not Found`: client id not found.
- `409 Conflict`: duplicate `external_id`.
- `422 Unprocessable Entity`: validation failure (e.g. invalid email, `external_id` format).
