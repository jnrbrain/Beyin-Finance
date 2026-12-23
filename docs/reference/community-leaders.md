---
description: Find and follow leaders, apply to become one, and change a leader profile.
---

# Community: leaders

Leaders are accounts that Beyin Finance approved to publish posts and courses. Follow
them, or apply to become one.

```{page-operations}
```

## List the leaders

```{operation} GET /tradingdata?request_type=community_leaders
:access: guest
:permission: read
:summary: Lists the leaders of the community.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `limit` | integer | No | Items per page, 1 to 50. Default 25. |
| `cursor` | string | No | `next_cursor` from the previous page |

```{request}
:query: limit=25
```

**Response**

```json
{
  "leaders": [
    {
      "beyin_id": "<BEYIN_ID>",
      "name": "CryptoTrader",
      "bio": "Full-time crypto analyst",
      "is_following": false
    }
  ],
  "count": 1,
  "next_cursor": "base64...",
  "has_more": true
}
```

`is_following` refers to your account. Without a key it is always `false`.

## List the accounts I follow

```{operation} GET /tradingdata?request_type=community_following
:access: key
:permission: read
:summary: Lists the accounts you follow, also if they are no longer leaders.
```

```{request}
```

**Response**

```json
{
  "following": [
    {
      "beyin_id": "<BEYIN_ID>",
      "name": "CryptoTrader",
      "nickname": "cryptotrader",
      "bio": "Market educator",
      "avatar_url": "https://example.com/avatar.jpg",
      "community_verified": true,
      "is_verified": true,
      "is_following": true,
      "post_count": 8,
      "comment_count": 23,
      "total_likes": 41,
      "follower_count": 125
    }
  ],
  "count": 1
}
```

## Follow a leader

```{operation} POST /user?request_type=community_follow
:access: key
:permission: write
:summary: Follows a leader, so you hear about new posts.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `leader_id` | string | Yes | The Beyin ID of the leader |

```{request}
{"leader_id": "AB2JK3"}
```

**Response**

```json
{"ok": true, "data": {"leader_id": "<BEYIN_ID>", "action": "followed"}}
```

## Unfollow a leader

```{operation} POST /user?request_type=community_unfollow
:access: key
:permission: write
:summary: Stops following a leader.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `leader_id` | string | Yes | The Beyin ID of the leader |

```{request}
{"leader_id": "AB2JK3"}
```

**Response**

```json
{"ok": true, "data": {"leader_id": "<BEYIN_ID>", "action": "unfollowed"}}
```

## Apply to become a leader

```{operation} POST /user?request_type=community_leader_apply
:access: key
:permission: write
:effect: Sends an application to the platform
:summary: Sends or updates your application to become a leader.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `display_name` | string | Yes | The name people see: 3 to 30 Latin letters, digits, or spaces |
| `reason` | string | Yes | Why you want to be a leader |
| `experience` | string | Yes | Your trading experience |
| `has_500_followers` | boolean | Yes | Must be `true`. You confirm that you have at least 500 followers. |
| `twitter`, `instagram`, `youtube`, `telegram` | string | No | Your profiles |

```{request}
{
  "display_name": "Finans Kulubu",
  "reason": "I share daily market notes.",
  "experience": "Six years of trading",
  "has_500_followers": true
}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "status": "pending",
    "display_name": "Finans Kulubu",
    "nickname": "finanskulubu",
    "applied_at": 1784990000,
    "updated": false,
    "message": "Application submitted. We will review and notify you."
  }
}
```

- The nickname is the name in lowercase without spaces. If it is taken, the API
  answers `409`.
- If your application is still open, a new request updates it.
- A leader cannot apply again (`409`).

## Get my leader application

```{operation} POST /user?request_type=community_leader_application_get
:access: key
:permission: read
:summary: Shows your latest application and its status.
```

```{request}
{}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "status": "pending",
    "is_leader": false,
    "display_name": "Finans Kulubu",
    "reason": "...",
    "experience": "...",
    "applied_at": 1784990000,
    "twitter": "",
    "instagram": "",
    "youtube": "",
    "telegram": ""
  }
}
```

`status` is `none`, `pending`, `approved`, `rejected`, or `withdrawn`. `none` means
that you never applied.

## Withdraw my leader application

```{operation} POST /user?request_type=community_leader_application_withdraw
:access: key
:permission: write
:effect: Withdraws an open application
:summary: Withdraws your open application. You can apply again later.
```

```{request}
{}
```

**Response**

```json
{"ok": true, "data": {"status": "withdrawn"}}
```

**Errors**

- `404`: you have no application.
- `409`: the application is no longer open.

## Update my leader profile

```{operation} POST /user?request_type=community_leader_update
:access: key
:permission: write
:effect: Changes your public profile
:summary: Changes your name, text, or picture. Only for leaders.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `display_name` | string | Yes | The new name: 3 to 30 Latin letters, digits, or spaces |
| `bio` | string | No | A text about you |
| `avatar_url` | string | No | The address of a picture |
| `avatar_key` | string | No | The key of an uploaded picture. This reference does not cover the upload. `avatar_s3_key` also works. |

```{request}
{"display_name": "Finans Kulubu Pro", "bio": "Crypto and forex"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "display_name": "Finans Kulubu Pro",
    "nickname": "finanskulubupro",
    "community_bio": "Crypto & Forex specialist",
    "avatar_url": "https://...",
    "avatar_s3_key": "<opaque avatar key>"
  }
}
```
