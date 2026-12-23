---
description: People you invited, your commission, and how to turn it into credits.
---

# Referrals

You earn a commission when people you invited make a payment. The usual rate is 20%
and can differ for your account. You turn the commission into credits.

Your invitation code is your Beyin ID.

```{page-operations}
```

## List the people I invited

```{operation} POST /user?request_type=referral_list
:access: key
:permission: read
:summary: Lists the accounts that registered with your code, newest first.
```

```{request}
{}
```

**Response**

```json
{
  "ok": true,
  "data": {
    "referrals": [
      {
        "beyin_id_masked": "AB**23",
        "joined_at": 1784900000,
        "plan": "starter"
      }
    ],
    "count": 1
  }
}
```

The IDs are partly hidden. `plan` is the current plan of the person.

## Turn commission into credits

```{operation} POST /user?request_type=referral_redeem
:access: key
:permission: credits
:cost: Free. It adds credits
:effect: Turns your commission into credits
:summary: Converts your available commission into credits at once.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `redeem_type` | string | Yes | Always `credits` |
| `amount` | number | Yes | The amount in USDT: at least 1, at most your available commission |

```{request}
{"redeem_type": "credits", "amount": 5}
```

**Response**

```json
{
  "ok": true,
  "data": {"redeem_type": "credits", "amount": 5.0, "status": "completed"}
}
```

- Commission becomes credits only. It cannot be paid out in money.
- Earnings from courses are separate. See
  [How instructors are paid](../education-instructors.md#how-instructors-are-paid).
- An amount below 1 or another `redeem_type` returns `400`.

## Enter the code of the person who invited me

```{operation} POST /user?request_type=set_inviter
:access: key
:permission: write
:effect: Links your account to the inviter for good
:summary: Saves who invited you. You can do this once, within 30 days of registration.
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `inviter_id` | string | Yes | The Beyin ID of the person: 6 uppercase letters and digits |

```{request}
{"inviter_id": "ABC123"}
```

**Response**

```json
{
  "ok": true,
  "data": {"inviter_id": "ABC123", "message": "Inviter ID set successfully"},
  "timestamp": 1787098000
}
```

You cannot enter your own code, and you cannot change the code later. An unknown
code returns `404`.
