# Retention

Lab corpus. Retention here is a fixture, not a measured production SLA.

## Chat transcripts

Keep agent transcripts for 30 days. After that, delete the raw tool
payloads. Do not store secrets in the long-term store.

## What we do not keep

API keys, session cookies, and full request bodies from auth
endpoints are not retained. Write a redacted summary if the incident
needs a record.
