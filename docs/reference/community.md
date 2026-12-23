---
description: The public chat, posts by leaders, comments, likes, and reports.
---

# Community: chat and posts

Everyone can read the public chat and the posts. Members write in the chat, like, and
comment. Only [leaders](community-leaders.md) publish posts.

```{page-operations}
```

## Read the chat

```{operation} GET /tradingdata?request_type=community_chat
:access: guest
:permission: read
:summary: Returns messages of a public chat channel.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `channel` | string | No | `global` (default), `lang:tr`, or `lang:en` |
| `limit` | number | No | Items per page, up to 1,000, which is also the default. Send a smaller number. |
| `cursor` | string | No | `next_cursor` from the previous page |

```{request}
:query: channel=global&limit=50
```

**Response**

```json
{
  "messages": [
    {
      "beyin_id": "<BEYIN_ID>",
      "message": "BTC looking bullish!",
      "created_at": "1784990000",
      "sort_key": "..."
    }
  ],
  "count": 50,
  "has_more": true,
  "next_cursor": "1784980000#..."
}
```

## Send a chat message

```{operation} POST /user?request_type=community_chat_message
:access: key
:permission: write
:effect: Publishes a message
:summary: Writes a message in a chat channel.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | Yes | Up to 500 characters |
| `channel` | string | No | `global` (default), `lang:tr`, `lang:en`, or a leader channel you may write in |
| `reply_to_id` | string | No | The message you answer |

```{request}
{"message": "Good morning", "channel": "lang:en"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "msg_id": "1784990000_<BEYIN_ID>",
    "sort_key": "1784990000#1784990000_<BEYIN_ID>",
    "channel": "global"
  }
}
```

## Delete a chat message

```{operation} POST /user?request_type=community_chat_delete
:access: key
:permission: write
:effect: Replaces the text of the message with a note
:summary: Deletes your own message, or any message in a channel you moderate.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sort_key` | string | Yes | The `sort_key` of the message |
| `channel` | string | No | The channel. Default `global`. |

```{request}
{"sort_key": "1784990000#1784990000_<BEYIN_ID>", "channel": "global"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "sort_key": "1784990000#1784990000_<BEYIN_ID>",
    "deleted": true,
    "deleted_by_author": true
  },
  "timestamp": 1784990100
}
```

The message stays in its place, so the replies still make sense. Its text changes to
`Bu mesaj silindi` ("This message was deleted"), or to
`Bu mesaj admin tarafından silindi` ("... by an admin").

**Errors**

- `400`: `sort_key` is missing, or the channel is not valid.
- `401 session_expired`: the key is missing.
- `403 forbidden`: the message is not yours, and you do not moderate the channel.
- `404 not_found`: the message is not in this channel.

## List posts

```{operation} GET /tradingdata?request_type=community_posts
:access: guest
:permission: read
:summary: Lists the posts of all leaders, newest first.
```

| Query parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `limit` | integer | No | Items per page, 1 to 50. Default 20. |
| `cursor` | string | No | `next_cursor` from the previous page |

```{request}
:query: limit=20
```

**Response**

```json
{
  "posts": [
    {
      "post_id": "post_AB2JK3_1784990000",
      "author_id": "AB2JK3",
      "author_name": "CryptoTrader",
      "title": "BTC analysis",
      "content": "...",
      "category": "analysis",
      "image_url": "",
      "like_count": "12",
      "comment_count": 3,
      "created_at": "1784990000"
    }
  ],
  "count": 1,
  "has_more": true,
  "next_cursor": "eyJwb3N0X2lkIjp7IlMiOiIuLi4ifX0="
}
```

`like_count` and `created_at` arrive as text. The address of an image works for a
short time only, so do not store it.

## List the posts of one author

```{operation} POST /user?request_type=community_post_list
:access: key
:permission: read
:summary: Lists the posts of one leader, newest first.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `author_id` | string | No | The Beyin ID of the leader. Without it, you get the posts of everyone. |
| `limit` | integer | No | Items per page, up to 50. Default 20. |
| `last_evaluated_key` | string | No | Cursor from the previous page |

```{request}
{"author_id": "AB2JK3", "limit": 20}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "posts": [
      {
        "post_id": "...",
        "title": "BTC Analysis",
        "created_at": "1784990000",
        "like_count": "3",
        "comment_count": "1"
      }
    ],
    "count": 20,
    "last_evaluated_key": "base64...",
    "has_more": true
  }
}
```

## Create a post

```{operation} POST /user?request_type=community_post_create
:access: key
:permission: write
:effect: Publishes a post and notifies your followers
:summary: Publishes a post. Only leaders can do this.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `content` | string | Yes | The text, up to 5,000 characters |
| `title` | string | No | The title |
| `category` | string | No | `analysis` (default), `market`, `strategy`, `signal`, `news`, or `education` |
| `image_url` | string | No | The `https` address of an image |
| `image_keys` | string[] | No | Up to 3 keys of uploaded images. This reference does not cover the upload. |

```{request}
{"title": "BTC analysis", "content": "The price holds above the 200-day average.", "category": "analysis"}
```

**Response**

```json
{"ok": true, "data": {"post_id": "post_<BEYIN_ID>_1784990000"}}
```

## Delete my post

```{operation} POST /user?request_type=community_post_delete
:access: key
:permission: write
:effect: Hides the post at once
:summary: Deletes a post that you wrote.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `post_id` | string | Yes | Your post |

```{request}
{"post_id": "post_AB2JK3_1784990000"}
```

**Response**

```json
{
  "ok": true,
  "data": {"post_id": "...", "deleted": true, "delete_after": 1786286000}
}
```

Readers no longer see the post. The platform keeps a copy for 15 days for
moderation and then removes it.

**Errors**

- `400`: `post_id` is missing.
- `403`: the post is not yours, or it is already hidden.
- `404`: the post does not exist.

## Like a post

```{operation} POST /user?request_type=community_post_like
:access: key
:permission: write
:summary: Adds your like to a post.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `post_id` | string | Yes | The post |

```{request}
{"post_id": "post_AB2JK3_1784990000"}
```

**Response**

```json
{"ok": true, "data": {"post_id": "...", "action": "liked"}}
```

If you already like the post, the API answers `409`.

## Comment on a post

```{operation} POST /user?request_type=community_post_comment
:access: key
:permission: write
:effect: Publishes a comment
:summary: Writes a comment under a post.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `post_id` | string | Yes | The post |
| `comment` | string | Yes | Up to 300 characters |

```{request}
{"post_id": "post_AB2JK3_1784990000", "comment": "Thank you"}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "post_id": "...",
    "comment_id": "comment_<BEYIN_ID>_1784990000",
    "action": "commented"
  }
}
```

## Report a post or message

```{operation} POST /user?request_type=community_post_report
:access: key
:permission: write
:effect: Sends a report to the moderators
:summary: Reports a post or a chat message.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | No | `post` (default) or `chat` |
| `post_id` | string | For a post | The post |
| `sort_key` | string | For a message | The `sort_key` of the chat message |
| `channel` | string | No | The channel of the message. Default `global`. |
| `reason` | string | No | A short reason, up to 120 characters. Default `other`. |

```{request}
{"type": "post", "post_id": "post_AB2JK3_1784990000", "reason": "spam"}
```

**Response**

```json
{"ok": true, "data": {"action": "reported"}}
```
