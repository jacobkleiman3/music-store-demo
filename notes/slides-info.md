# Music Store Demo - Slide Deck Overview

## Presentation Flow

**Part 1: Slides 1-7** (setup and context)
↓
**Part 2: LangSmith Studio Demo** (bulk of time - live agent interaction)
↓
**Part 3: Slide 8** (close with next steps)

---

## Slide Breakdown

### Slide 1: Title
**Content:** "LangChain at MusicCo"

**Value:** Sets the stage and frames this as a tailored presentation for the customer (MusicCo). Establishes this isn't a generic pitch but a specific solution for their use case.

---

### Slide 2: Agenda
**Content:**
1. Recap
2. Our Product Suite
3. Agent Architecture
4. Demo
5. Next Steps

**Value:** Gives the audience a roadmap of what to expect. Signals that most of the time will be spent on the demo (item 4), with slides providing just enough context to make the demo meaningful.

---

### Slide 3: Recap
**Content:**
- **Goal:** Build a customer support bot for your music store
- **Challenge:** Need a reliable, production-ready solution that can handle a variety of tasks
- **Today:** A roadmap from prototype to production using our products and expertise

**Value:** Reframes the conversation around the customer's problem, not your product. Shows you understand their goal and acknowledges the real challenge (production-readiness, not just building a demo). Positions LangChain as a partner with a clear path forward.

---

### Slide 4: Product Suite
**Content:** Nested diagram showing:
- **Open Source:** LangChain → LangGraph → create_agent / create_deep_agent
- **Commercial:** LangSmith (debugging, monitoring, evaluation)

**Value:** Explains how the pieces fit together without overwhelming detail. Key message: you get a complete stack from low-level components (LangChain) to high-level abstractions (create_agent), plus the observability layer (LangSmith) needed for production. Differentiates OSS from commercial offering.

---

### Slide 5: Why LangSmith is Critical
**Content:**
- Production requires thorough testing, monitoring, and debugging
- LLM apps are harder: nondeterministic, logic in traces not code, models change
- LangSmith provides observability, evaluation, and debugging purpose-built for LLM systems
- Includes screenshot of LangSmith trace UI

**Value:** This is the "why should I pay for LangSmith" slide. Articulates the unique challenges of LLM applications that make traditional observability tools insufficient. The trace screenshot provides a concrete preview of what they'll see in the demo.

---

### Slide 6: Customer Support Agent
**Content:**
- **Start simple:** The simpler, the more reliable
- **Tooling:** Music search, view orders/invoices, process refunds
- **Iterate:** Add new tools and refine based on real-world performance
- Diagram showing create_agent architecture (request → model → tools → results loop)

**Value:** Introduces the specific agent they're about to see demoed. The architecture diagram helps them understand the agent loop conceptually before seeing it in action. "Start simple" messaging manages expectations and positions iterative development as the right approach.

---

### Slide 7: Demo
**Content:** "Demo" (transition slide)

**Value:** Clean break before switching to LangSmith Studio. Signals to the audience that the slide portion is pausing and live interaction is beginning. Good moment to ask if there are questions before diving in.

---

### Slide 8: Next Steps
**Content:**
- **Define scope:** Align on use cases, tooling requirements, and success criteria
- **Build & evaluate:** Develop the agent with LangChain OSS, test and iterate using LangSmith
- **Deploy & monitor:** Launch to production with LangSmith observability in place
- *"We'll work with your team to determine the right LangSmith plan and seats for your needs."*

**Value:** Provides a clear call-to-action and concrete path forward. The three phases (scope → build → deploy) give structure to what could feel like an overwhelming project. The closing line opens the door to a commercial conversation without being pushy.

---

## Demo Section (Between Slides 7 and 8)

This is where the bulk of the presentation time should be spent. Key things to demonstrate in LangSmith Studio:

1. **Basic agent interaction** - Show the agent responding to customer queries
2. **Tool execution** - Demonstrate music search, purchase history, invoice details
3. **Tracing** - Walk through the trace view showing model calls, tool invocations, timing
4. **Customer Confirmation** - Trigger the refund flow to show confirmation workflow
5. **Evaluation capabilities** - Optionally show how evals work for quality assurance

The slides provide context; the demo provides proof.
