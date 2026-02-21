# Music Store Demo - Presentation Script

## Overview
- **Total slides:** 8
- **Flow:** Slides 1-7 (context) -> Live Demo -> Slide 8 (close)
- **Most time:** Spent on the live demo section

---

## Slide 1: Title
**"LangChain at MusicCo"**

### Script
> "Thanks everyone for joining today. I'm excited to walk you through how LangChain can help MusicCo build a production-ready customer support solution.
>
> This isn't a generic product pitch - we've put together something specific to your use case, and I'll be showing you a working prototype built with your actual data."

**Transition:** "Let me quickly run through our agenda."

---

## Slide 2: Agenda
**Agenda: Recap, Our Product Suite, Agent Architecture, Demo, Next Steps**

### Script
> "Here's our plan for today:
>
> Quick recap of your goals, then I'll show you how our products fit together.
>
> The bulk of our time will be spent in LangSmith. I've built a simple customer support agent using your data as an example - but the agent itself isn't the point. The point is showing you how LangSmith lets you develop, debug, and evaluate these systems so they're actually production-ready.
>
> We'll wrap with concrete next steps."

**Transition:** "So let's start with a quick recap of where we are."

---

## Slide 3: Recap
**Goal / Challenge / Today**

### Script
> "Your goal is straightforward: build a customer support bot for your music store. You want something that can help customers find music, check their orders, and handle common support requests.
>
> The challenge - and this is the hard part - is that you need something reliable and production-ready. It's one thing to build a demo that works 80% of the time. It's another to build something you can actually deploy to real customers.
>
> That's what today is about. I want to show you a roadmap from prototype to production using our products and our expertise working with companies at your scale."

**Transition:** "Let me show you how our products fit together to make this possible."

---

## Slide 4: Product Suite
**How our product suite fits together (nested diagram)**

### Script
> "Here's how everything fits together.
>
> Starting at the foundation, we have LangChain - our open source framework. This gives you the building blocks for connecting language models to your tools, data, and APIs.
>
> Built on top of that is LangGraph, which handles the orchestration - the workflow of how your agent thinks, acts, and responds.
>
> At the highest level, we provide pre-built abstractions. For your use case, we're using `create_agent`, which is designed for standard tool-calling tasks like customer support. For more complex, long-running tasks, there's also `create_deep_agent`, but we don't need that here.
>
> All of this is open source. You can see the code, modify it, and deploy it however you want.
>
> Then there's LangSmith - our commercial platform. This is where debugging, monitoring, and evaluation happen. And as I'll show you in the demo, this is what makes the difference between a prototype and a production system."

**Transition:** "Let me explain why LangSmith is so critical for production."

---

## Slide 5: Why LangSmith is Critical
**Why is LangSmith critical for prod-level applications?**

### Script
> "To ship anything to production, you need thorough testing, monitoring, and debugging. That's true for any software.
>
> But with LLM applications, this is significantly harder. Three reasons:
>
> First, these systems are nondeterministic. The same input can produce different outputs. You can't just write a unit test and call it done.
>
> Second, the logic lives in the traces, not in the code. When something goes wrong, you can't just read your codebase to figure out why. You need to see what the model actually did.
>
> Third, models change. Anthropic and OpenAI update their models, and suddenly your agent behaves differently. You need to catch that.
>
> That's where LangSmith comes in. It provides observability, evaluation, and debugging that's purpose-built for LLM systems.
>
> [Point to screenshot] This is what a trace looks like in LangSmith. You can see every step the agent took, how long each step took, what the model saw, and what it decided to do. I'll show you this live in a minute."

**Transition:** "Now let's look at the specific agent we built for your use case."

---

## Slide 6: Customer Support Agent
**Customer Support Agent architecture diagram**

### Script
> "Here's the customer support agent we put together.
>
> Our philosophy is to start simple. The simpler the system, the more reliable it is. You can always add complexity later - it's much harder to remove it.
>
> For tooling, we've given the agent three core capabilities:
> - Music search and discovery - so customers can find tracks, albums, and artists
> - View orders and invoices - so customers can check their purchase history
> - Process refund requests - with a customer confirmation step
>
> [Point to diagram] This diagram shows how `create_agent` works. A request comes in, the model decides what to do, it takes an action using one of the tools, observes the result, and either responds or takes another action. It's a simple loop, but it's powerful.
>
> The key is that we iterate from here. Once this is deployed, we use LangSmith to see how it's actually performing with real customers, then add new tools and refine the design based on that data."

**Transition:** "Alright, enough slides. Let me show you this in action."

---

## Slide 7: Demo
**"Demo"**

### Script
> "Let's switch over to LangSmith Studio and see this working.
>
> Before I do - any questions so far about the architecture or how the products fit together?"

**[Pause for questions]**

> "Great, let me pull up the demo."

---

## Live Demo Section (LangSmith Studio)

### Setup
Switch to LangSmith Studio at `https://smith.langchain.com/studio/`

### Demo Flow

**1. Basic Agent Interaction**
> "This is LangSmith Studio. It's our development environment for building and testing agents.
>
> I'm logged in as a customer - let's say Customer 5, Frantisek from Czech Republic. The agent knows who I am through our context system, so it will only show me my data.
>
> Let me start with a simple question..."

**Example prompt:** "What rock albums do you have?"

> "Watch what happens here. The agent receives my question, decides it needs to search for music, calls the search tool, and then formats a response. You can see each step in the trace."

**2. Tool Execution - Purchase History**
> "Now let me ask about my orders..."

**Example prompt:** "Can you show me my purchase history?"

> "The agent calls the purchase history tool, but notice it's scoped to my customer ID. I can't see anyone else's data. This is how you build secure, multi-tenant systems."

**3. Tool Execution - Invoice Details**
> "Let me drill into one of those invoices..."

**Example prompt:** "Can you show me the details of invoice 76?"

> "Now we're calling a different tool to get the line items. The agent chains these together automatically."

**4. Tracing Walkthrough**
> "Let me show you the trace view in more detail.
>
> [Click into trace]
>
> This waterfall view shows exactly what happened. You can see the model call took about 2 seconds, then the tool execution, then another model call to format the response.
>
> If something goes wrong - a slow response, a bad answer, an error - this is where you debug it. You can see the exact prompt the model received, the exact response it generated, and every decision it made.
>
> This is what I meant about the logic living in the traces. You can't figure this out by reading code."

**5. Customer Confirmation (Refund)**
> "Now let me show you the refund flow. This is where customer confirmation comes in."

**Example prompt:** "I'd like a refund on invoice 76"

> "Watch what happens. The agent recognizes this is a refund request and calls the refund tool. But instead of executing immediately, it pauses and waits for customer confirmation.
>
> [Show the confirmation UI]
>
> The customer is asked to confirm they want to proceed with the refund. The customer gets to review what they're requesting before any money moves.
>
> This is how you handle high-stakes operations. The AI handles the routine work, but humans stay in control of sensitive decisions."

**6. (Optional) Evaluation Capabilities**
> "One more thing I want to show you - evaluations.
>
> [Navigate to evaluations if time permits]
>
> We've set up automated tests that run against the agent. One checks that it's calling the right tools - that's deterministic. The other uses an LLM to judge whether the responses are correct and helpful.
>
> This is how you maintain quality as you iterate. Every time you change the prompt or add a tool, you run the evals to make sure you didn't break anything."

### Wrap-up Demo
> "That's the agent in action. What questions do you have about what you just saw?"

**[Pause for questions and discussion]**

---

## Slide 8: Next Steps
**Define scope / Build & evaluate / Deploy & monitor**

### Script
> "Let me wrap up with concrete next steps.
>
> Phase one is defining scope. We need to align on exactly what use cases the agent should handle, what tools it needs, and what success looks like. What's the error rate you're willing to accept? What's the latency requirement?
>
> Phase two is build and evaluate. We develop the agent using our open source tools - LangChain and LangGraph - and we test and iterate using LangSmith. This is where most of the work happens.
>
> Phase three is deploy and monitor. We launch to production with LangSmith observability in place from day one. You'll have dashboards, alerts, and the ability to debug any issue in production.
>
> [Point to bottom text] We'll work with your team to figure out the right LangSmith plan and seats for your needs. There are options depending on your scale and requirements.
>
> What questions do you have, and what would be a good next step from your side?"

---

## Key Messages to Reinforce Throughout

1. **This is tailored to MusicCo** - not a generic pitch
2. **Start simple, iterate** - complexity comes later based on real data
3. **The demo is proof** - slides provide context, the demo provides evidence
4. **LangSmith is the differentiator** - OSS tools are table stakes; observability is what enables production
5. **Clear path forward** - scope, build, deploy - not an open-ended engagement

## Potential Questions to Prepare For

- "How much does LangSmith cost?"
- "Can we self-host this?"
- "How does this compare to [competitor]?"
- "What happens if the model hallucinates?"
- "How do we handle PII/data privacy?"
- "What's the latency like?"
- "Can it handle multiple languages?"
- "How do we integrate this with our existing systems?"

## Demo Backup Plan

If the live demo has issues:
1. Have pre-recorded traces in LangSmith ready to show
2. Walk through the code in the repo to explain architecture
3. Show evaluation results as evidence of quality
