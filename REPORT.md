# Report, lab 29

**Name: Sobar Danil**
**Group: PO 25-Z**

## PR

- My `background` PR: https://github.com/Danil-ai-sys/kilc-po25-z-backend-lab29-Danil-ai-sys/pull/1

## Requests in /docs

| # | Request | Status |
|---|---|---|
| 1 | `POST /auth/token` with a wrong password, 5 times. The 5th answer | 401 |
| 2 | The same once more. The 6th answer | 429 |
| 3 | Right away, the right password | 429 |
| 4 | The other user makes an action on your item. `GET /users/me/notifications` as you | 200 |
| 5 | `GET` your `avatar_url` with `?size=small` | 200 |
| 6 | `GET` your `avatar_url` with `?size=huge` | 422 |

What was in the `retry-after` header on line 2? What does the number mean?

60: the number of seconds to wait before the next login attempt for this name from this address.

## Background tasks

Why does `notify` open its own session instead of using the route's `session`? One sentence.

The request's session is already closed when the background task runs, so the task must open a new one.

Name one more slow job in your service that could run in the background. One sentence.

Sending an email to the previous highest bidder when someone places a higher bid.

## Limits

A bot tries 1000 passwords for the user `aida`. With your code, how many tries can it make in one hour? Show the sum.

From one address: 5 failed tries per minute x 60 minutes = 300 tries in one hour, so it cannot try all 1000.

Why is the login key the address and the name together, not only one of them? One sentence.

With the name only anyone could lock another person's account, and with the address only one person could lock everybody who shares that address.
