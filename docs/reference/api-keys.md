---
description: Create, check, and revoke the API key of your account.
---

# API keys

An account has one API key at a time. You create and revoke it in the app or on
the website. A program can only check its status.

[Access and API keys](../authentication.md) explains how to use a key.

```{page-operations}
```

## Check my key

```{operation} POST /user?request_type=api_key_status
:access: key
:permission: read
:summary: Tells whether a key exists and what it may do. It never returns the secret.
```

```{request}
{}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "has_key": true,
    "key": {
      "api_key": "<API_KEY>",
      "label": "Trading dashboard",
      "permissions": ["read"],
      "created_at": 1787098000
    },
    "max_keys": 1,
    "scope_version": 1
  }
}
```

Without a key, `has_key` is `false` and `key` is `null`.

## Create a key

```{operation} POST /user?request_type=api_key_generate
:access: session
:effect: Creates a key
:summary: Creates the API key of your account.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `label` | string | Yes | A name for the key, 1 to 64 characters |
| `permissions` | string[] | No | Any of `write`, `credits`, `trade`. Every key also has `read`. |

```{request}
{"label": "Trading dashboard", "permissions": ["read"]}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "api_key": "<API_KEY>",
    "api_secret": "<API_SECRET>",
    "scope_version": 1,
    "permissions": ["read"]
  }
}
```

:::{warning}
The secret appears only in this answer. If the answer is lost, check the key
status. If a key exists, revoke it and create a new one.
:::

**Errors**

- `400`: the label is empty or too long, or a key already exists.
- `403`: the request came with an API key instead of a session.
- `503 api_key_store_unavailable`: check the key status before you try again.

## Revoke a key

```{operation} POST /user?request_type=api_key_revoke
:access: session
:effect: Ends the key for good
:summary: Ends a key. You cannot bring it back.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `api_key_id` | string | Yes | The key to revoke |

```{request}
{"api_key_id": "<API_KEY>"}
```

**Response**

```json
{"ok": true, "data": {"deleted": true}}
```

The change can take a moment to reach every operation.

**Errors**

- `400`: `api_key_id` is missing.
- `403`: the key is not yours, or the request came with an API key.
- `503 api_key_store_unavailable`: check the status later. If the key is still
  active, revoke it again.

## Replace a key

1. Stop the program that uses the old key.
2. Revoke the old key.
3. Check that the status shows no key.
4. Create the new key and give it to the program.
