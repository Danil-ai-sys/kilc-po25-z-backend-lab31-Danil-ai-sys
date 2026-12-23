# Report, lab 31

**Name: Sobar Danil**
**Group: PO 25-Z**

## PR

- My `docs-logs` PR:

## Logs

Copy here one log line of a normal request and the line of a failed login (from your terminal or from Render **Logs**):

```
{"time": "2026-12-23T08:38:28", "level": "INFO", "message": "GET /health 200 29 ms", "request_id": "fd8dab7333064d69800bd37e2f8c2f8e"}
{"time": "2026-12-23T08:38:28", "level": "WARNING", "message": "failed login for aida", "request_id": "ba3ccf240c6f43248e65e5bc30b2f7cb"}
```

Send `GET /api/v1/users/me` without a token. What status, and what `request_id` came back in the `X-Request-ID` header? Find the log line with the same id and copy it:

Status 401, `request_id`: `d2735d90c032440eae1e45775a7af6b3`.

```
{"time": "2026-12-23T08:38:28", "level": "INFO", "message": "GET /api/v1/users/me 401 1 ms", "request_id": "d2735d90c032440eae1e45775a7af6b3"}
```

Why must a password or a token never be in the log? One sentence.

Many people read logs and they are kept for a long time, so anyone who sees them could log in as that user.

## Versions

You want to rename the field `display_name` to `nickname`. Old phone apps still send `display_name`. What do you do so that they keep working? Two sentences.

I add `nickname` in a new `/api/v2` and keep `/api/v1` working with `display_name`, both using the same database field. The old version is marked deprecated and removed only when no app uses it any more.
