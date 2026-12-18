# Demo Shop — backend

The API for the Skyramp Demo Shop, a small e-commerce sample app: products, product reviews and orders.
Built with FastAPI on Redis (RedisJSON + RediSearch).

Related repositories:
- [demoshop-frontend](https://github.com/skyramp/demoshop-frontend): the web UI
- [demoshop-tests](https://github.com/skyramp/demoshop-tests): the test suite for this API

## Run it

```bash
docker compose up -d --build
curl http://localhost:8000/health
```

This starts Redis, loads the seed data, and serves the API on port 8000.
The interactive API docs are at <http://localhost:8000/api/docs>; the OpenAPI schema is at <http://localhost:8000/openapi.json>.

## Sessions

This is a local sample: the session ID only keeps visitors' data apart and is not authentication. Run it on your own machine and do not put real data in it.

Every request carries a session ID, either as `Authorization: Bearer <session-id>` or as an `X-Session-Id` header.
Each session gets its own copy of the seed data (expires after 4 hours), and `POST /api/v1/reset` restores a session to the seed state.

```bash
curl -H "X-Session-Id: my-session" http://localhost:8000/api/v1/products
```

## Endpoints

All under `/api/v1`:

| Resource | Endpoints |
|---|---|
| Products | `GET/POST /products`, `GET /products/count`, `GET/PUT/DELETE /products/{product_id}` |
| Reviews | `GET/POST /products/{product_id}/reviews`, `GET /products/{product_id}/reviews/summary` |
| Orders | `GET/POST /orders`, `GET /orders/count`, `GET/DELETE /orders/{order_id}` |
| Reset | `POST /reset` |

## Configuration

Settings are read from environment variables (defaults in `src/demoshop/core/config.py`).
`REDIS_HOST` and `REDIS_PORT` point the API at Redis.

## Product names and images

The sample catalogue uses real product and brand names for illustration only. They belong to their owners and are not covered by this repository's license.
