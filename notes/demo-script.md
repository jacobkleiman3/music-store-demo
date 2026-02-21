# Demo Script: Music Store Support Bot

## Setup

**Customer:** Robert Brown (ID: 29)
**Configuration:** Set `customer_id: 29` in Studio's context configuration

---

## Turns:
> I'm looking for some rock music, maybe something by Led Zeppelin?
> What have I bought recently?
> What was in that 409 order?
> I'd like a refund on that order - I accidentally bought it twice.

---

## Turn 1: Music Discovery

**User:**
> I'm looking for some rock music, maybe something by Led Zeppelin?

**Expected behavior:** Agent uses `search_music` tool with artist filter, returns tracks like "Whole Lotta Love", "Black Dog", etc.

**What to highlight:**
- Natural language understanding
- Tool selection and parameter extraction
- Trace view: show the tool call and response

---

## Turn 2: Purchase History

**User:**
> Can you show me what I've bought recently?

**Expected behavior:** Agent uses `get_purchase_history`, returns Robert's invoices including Invoice #409 (U2 tracks).

**What to highlight:**
- Customer context injection - agent knows who they are without being told
- Trace view: show how `CustomerContext` is passed to the tool
- Security model: queries are automatically scoped to this customer

---

## Turn 3: Invoice Details

**User:**
> What was in that 409 order?

**Expected behavior:** Agent uses `get_invoice_details` for Invoice #409, returns the 6 U2 tracks (Discotheque, Staring At The Sun, etc.)

**What to highlight:**
- Multi-turn conversation state - agent remembers the invoice from previous turn
- Same security pattern: can only view their own invoices

---

## Turn 4: Refund Request (The "Wow" Moment)

**User:**
> Actually, I'd like a refund on that order - I accidentally bought it twice.

**Expected behavior:** Agent calls `request_refund` but execution **pauses** for customer confirmation.

**What to highlight:**
- Confirmation middleware triggers
- Show the pending/interrupted state in Studio
- Explain: "For sensitive operations like refunds, we require customer confirmation before execution"
- Approve the request, watch it resume and complete
- This is a production-ready pattern for real customer support bots

---

## Key Points Per Turn

| Turn | Capability | LangSmith Feature |
|------|------------|-------------------|
| 1 | Music search | Trace visualization |
| 2 | Purchase history | Runtime context injection |
| 3 | Invoice details | Multi-turn state |
| 4 | Refund request | Customer confirmation interrupt |

---

## If Asked: "How do you prevent customers from seeing other customers' data?"

**Answer:** The `customer_id` comes from the authenticated session context, not from user input. Tools receive it via `ToolRuntime[CustomerContext]` server-side. There's no parameter the customer can manipulate - the agent literally cannot query another customer's data because it never has access to other customer IDs.

---

## Sample Data Reference

**Robert Brown's Recent Invoices:**
- Invoice #409 (2025-12-06) - $5.94 - U2 tracks
- Invoice #387 (2025-09-03) - $3.96
- Invoice #364 (2025-06-01) - $1.98

**Invoice #409 Contents:**
- Trash, Trampoline And The Party Girl - U2
- Love And Peace Or Else - U2
- Crumbs From Your Table - U2
- Discotheque - U2
- Staring At The Sun - U2
- The Playboy Mansion - U2
