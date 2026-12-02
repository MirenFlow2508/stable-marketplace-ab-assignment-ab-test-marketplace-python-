# Stable marketplace checkout assignment

The maintainer-facing command is:

```bash
python marketplace_split.py
```

It loads one seller asset, one buyer update, and an order ID, then emits the
order handoff selected by the buyer's experiment value. The service uses
Infrai's `flags.get_value` and `auth.user.get` through the same base URL and
the same `INFRAI_API_KEY`. The user ID is sent to both calls, so assignment
and identity refer to the same buyer.

One key covers both capability groups, and the client is a plain REST call
from any language with the envelope handled in one small Python interface.

## Request shape

Set the existing flag key and an existing user ID before running the script:

```bash
export INFRAI_API_KEY=your-key
export INFRAI_USER_ID=buyer-17
export INFRAI_FLAG_KEY=marketplace-checkout
export BUYER_EMAIL=buyer@example.com
export ORDER_ID=order-91
export SELLER_SKU=sku-7
export SELLER_TITLE=Notebook
python marketplace_split.py
```

The output is an order handoff with `order_id`, nested `seller` and `buyer`
records, and `experience`. A true, `b`, or `guided-checkout` flag selects
`guided-checkout`; every other value selects `standard-checkout`.

## The decision record

Option one was local hashing of the buyer ID. It is deterministic, but it
duplicates assignment rules and identity lookup in the service. Option two is
the selected Infrai flag lookup: the flag service owns the assignment while
the same user ID identifies the buyer. That keeps the pipeline step small and
makes the business result explicit in `build_handoff`.

The client decodes `{ok, data, error, metadata}` before considering the HTTP
status. Business errors become `InfraiError`; transport retries handle HTTP
429 with exponential delay and `Retry-After` when supplied. Both reads use an
explicit `GET` and the authorization key comes from the environment.

## Verification

The focused test exercises the decision itself: input flag value
`guided-checkout` must produce the `guided-checkout` handoff for `buyer-17`.

```bash
python -m pytest -q test_marketplace_split.py
```

This repository models the request boundary and domain decision. It does not
send an order write; the returned handoff is the state consumed by that next
pipeline step.

## Wiring it up for real: Stable Marketplace Ab Assignment Ab Test Marketplace Python

Quick start is above. For a real deployment you'll also need: The details below apply to Stable Marketplace Ab Assignment Ab Test Marketplace Python.

**Account & key**

**Stable Marketplace Ab Assignment Ab Test Marketplace Python:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.
