# INF-14 · Enterprise API & Identity Integration Lab

**Status:** Runnable Python reference prototype · synthetic API policy · automated tests

Validates a small API catalogue: unique operation IDs, HTTP methods, paths, declared authentication modes, required scopes and caller grants. Demonstrates authorization policy decisions without implementing an identity provider.

```bash
python -m unittest discover -s projects/INF-14-enterprise-api-identity-integration-lab/tests -v
python projects/INF-14-enterprise-api-identity-integration-lab/src/api_policy.py projects/INF-14-enterprise-api-identity-integration-lab/examples/api_catalogue.json
```

The policy model is not OIDC, OAuth token validation, an API gateway or cryptographic verification. It does not issue tokens, validate signatures, establish sessions or connect to an identity provider. Production deployment requires standards-compliant libraries, issuer/audience validation, key rotation, TLS, rate limiting and security review.
