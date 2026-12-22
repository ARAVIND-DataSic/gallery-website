# Gallery website

Read this file before editing. Check git status -sb and git remote -v in the repository root. Preserve other developers’ edits. Use your own branch and open a pull request into main. Leave commits, pushes, merges and deployments to the developer unless explicitly requested. Never commit secrets, local databases or installed dependencies.

## Frontend developer
Work in frontend/ on frontend or a feature branch. Run node --test frontend/tests/*.test.js on Node 24 or open frontend/index.html directly for a browser check. Keep the gallery usable with keyboard, touch and small screens. Test search, categories, saved items across reloads, and viewer navigation. Treat remote metadata as text. Keep database credentials and privileged operations out of the browser.

## Backend developer
Use backend/ on backend or a feature branch. Document the chosen runtime, start command, environment variable names and test command when adding the service. Validate incoming values, enforce authorization for writes, use parameterized queries and return safe errors. Test populated and empty results, invalid inputs and service failures. Coordinate schema changes with the database developer.

## Database developer
Use database/ on a separate branch such as database. Keep ordered migrations and development fixtures separate. Document setup, constraints and recovery steps. Use stable artwork IDs. Test migrations on a disposable database, including duplicate IDs, missing fields and rollback or recovery. Never reset shared data without explicit approval.

## Proposed integration
The frontend currently uses local illustrations. Agree on this contract before connecting services. GET /api/artworks would return a JSON array of objects like
```json
[{"priceCents":4900,"currency":"USD","stock":10,"format":"36 × 30 cm unframed matte print","id":"ember","title":"Ember Coast","artist":"Mira Vale","category":"Landscape","imageUrl":"/images/ember.svg","alt":"Orange sun above layered hills"}]
```
Use a unique string id and a trusted image URL. Render the URL as an image, never as inline markup from the API. Return [] for an empty collection. Saved IDs currently stay in the browser. Account sync and uploads require a separate agreement.

Keep changes in your area. Discuss shared contracts with the other developers first. In the handoff list changed files, tests run, remaining limitations and any integration steps.

## Art marketplace
The demo sells repeatable prints with sample USD prices. Confirm currency, fulfillment and whether originals are also sold before release. Originals need a stock limit of one.

- Frontend agents should test price sorting, cart persistence, quantity changes, removal and review. Display server quotes for final totals. Keep the demo free of real payment and address fields.
- Backend agents should agree on a quote endpoint accepting artwork IDs and quantities. Validate stock and quantities, calculate prices, shipping and taxes on the server, and reject stale quotes. Use a hosted payment provider and idempotent order creation. Verify payment notifications before marking an order paid.
- Database agents should store prices in integer minor units with currency, enforce nonnegative inventory, and reserve inventory atomically. Preserve order line prices and enforce unique payment event IDs. Test two buyers competing for the last item.
