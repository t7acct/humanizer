The API rate limiter uses a token bucket for each API key. Each bucket holds up to 20 tokens and refills at 100 tokens per minute, equivalent to one token every 0.6 seconds. Each request needs one token to proceed. Requests that use the same key draw from the same bucket, so two clients sharing a key also share its allowance.

The bucket size determines how large a burst the API can accept. For example, if a client sends 25 requests with a full bucket before another token becomes available, the first 20 can proceed. The remaining five receive HTTP 429. Waiting a full minute is unnecessary: the client can send another request as soon as one token becomes available. Waiting longer lets tokens accumulate, but the bucket never holds more than 20.

A 429 response includes a `Retry-After` header that tells the client how long to wait before trying again. Clients should follow that header rather than retry immediately. Internal services using the `X-Internal-Key` header are exempt from the limiter.

The limiter stores per-key bucket state in Redis with a two-minute expiry. That expiry governs how long Redis retains the state; it is not a two-minute rate-limit window. The limiter adds about 0.4 ms per request.

On 4 August, after the mobile app release, the sustained limit increased from 60 to 100 requests per minute. For capacity planning, use 100 per minute as the sustained rate per key and 20 as the maximum burst a full bucket can absorb at once.