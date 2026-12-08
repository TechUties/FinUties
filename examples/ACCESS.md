# Access: what you can do with and without a key

## Without a key

You can start right away. These routes answer without a key:

| What | Route |
| --- | --- |
| What the API is and where to start | `GET /` |
| Is it up | `GET /health` |
| How fresh each data domain is | the data freshness route in [`00-basics/00_start_without_a_key.ipynb`](00-basics/00_start_without_a_key.ipynb) |
| Ready-made questions with their exact path | `GET /api/v1/recipes` |
| Every data domain and its resources | `GET /api/v1/resources` |
| Plain-language explanations of terms | `GET /api/v1/knowledge/glossary` |
| A plain-language overview of a few markets, the market names it knows, and what a reason code means | `GET /api/v2/brief`, `GET /api/v2/instruments`, `GET /api/v2/explain/{code}` |

Without a key the `/api/v2` routes allow about 60 requests per hour from one address. [`00-basics/00_start_without_a_key.ipynb`](00-basics/00_start_without_a_key.ipynb) calls all of them.

## A free account key

Sign-up is currently a waitlist. Join it at [finuties.com/register](https://www.finuties.com/register/); when your account is open, copy your key from Settings. The key is personal and is sent as `Authorization: Bearer <key>` (or `X-API-Key: <key>`).

**What a free key covers:** raw data from the free data set (filings, ownership, equities, positioning, rates, economics and calendar), over REST and MCP, with the same key. Every route the examples use is in that set (see [`routes.txt`](routes.txt)); some datasets inside these domains may still need a paid plan, and the API answers `402` for them. Analytics and the analysis assistant are not part of a free key and are not used in this repository.

**Limits of a free key:**

| Limit | Value |
| --- | --- |
| Requests per minute | 180 |
| Requests per day | 20,000 |
| Requests at the same time | 10 |
| Key lifetime | 30 days, then create a new key in Settings |

When you hit a limit the API answers `429` with a `Retry-After` header. The shared clients wait and retry for you (up to 60 seconds); longer waits come back as a plain error message.

## Pro and Business

**Pro** is for one person who works with the data every day: higher limits, the datasets outside the free set, and the analytics FinUties computes on top of the raw data, with the same key and the same API.

**Business** is for teams and companies that build on FinUties: several keys and users, limits that fit a product, terms for use inside your own services, and a contact for questions about data and licences.

Current plans, prices and limits are on [finuties.com](https://www.finuties.com). Nothing in this repository needs Pro or Business.

## Keep your key safe

- Keep it in `FINUTIES_API_KEY` or in a local `examples/.env` file. Only `.env.example` is committed; `.env` is ignored by git.
- Never paste a key into code, a notebook, an issue or a screenshot. The examples print which account fields came back, never their values.
- If a key may have leaked, delete it in Settings and create a new one.
- Found a security problem? Write to [security@finuties.com](mailto:security@finuties.com) (see [SECURITY.md](../SECURITY.md)). Please do not open a public issue.

Educational example. FinUties is not a broker and does not give investment advice.
