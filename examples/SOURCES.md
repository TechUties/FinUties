# Sources and licences

Where the data behind each route comes from, under which licence, and how to credit it when you show it. The examples fetch data when you run them; **outputs are never committed** to this repository. The files in [`_fixtures/`](_fixtures/) are synthetic: generated numbers with real field names, not data from any of these sources.

| Route | Source | Licence | Attribution |
| --- | --- | --- | --- |
| `/api/v1/cftc/legacy_futures-facts` | US Commodity Futures Trading Commission, Commitments of Traders | US government work (public domain) | Source: CFTC |
| `/api/v1/economics/bls-series` | US Bureau of Labor Statistics | US government work (public domain) | Source: BLS |
| `/api/v1/economics/eia-series` | US Energy Information Administration | US government work (public domain) | Source: EIA |
| `/api/v1/rates/treasury-yield-series` | US Treasury, Fiscal Data | US government work (public domain) | Source: US Treasury |
| `/api/v1/holdings/top-companies` | US SEC EDGAR, Form 13F filings | US government work (public domain) | Source: SEC EDGAR |
| `/api/v1/calendar/economic/events` | Release schedules published by the agencies (BLS, BEA, Federal Reserve and others) | US government work (public domain) | Source: the agency named in each row |
| `/`, `/health`, data freshness, `/api/v1/recipes`, `/api/v1/resources`, `/api/v1/auth/me` | FinUties | FinUties terms | FinUties |
| `/api/v1/knowledge/glossary` | FinUties knowledge base | FinUties terms | FinUties |
| `/api/v2/brief`, `/api/v2/instruments`, `/api/v2/explain/{code}` | FinUties, written from its own analyses | FinUties terms | FinUties |
| `/mcp/jsonrpc` | Same data as the REST routes above | as the route it reads | as the route it reads |

Terms of the original sources:

- CFTC: https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
- BLS: https://www.bls.gov/opub/copyright-information.htm
- EIA: https://www.eia.gov/about/copyrights_reuse.php
- US Treasury Fiscal Data: https://fiscaldata.treasury.gov/about-us/
- SEC EDGAR: https://www.sec.gov/privacy#dissemination
- FinUties: https://www.finuties.com/terms

Public domain means you may reuse the numbers; please still name the source. Revisions and corrections belong to the original publisher. When a route's answer names its own source, that name wins over this table.

Educational example. FinUties is not a broker and does not give investment advice.
