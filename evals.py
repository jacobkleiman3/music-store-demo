"""Evaluation script comparing prototype vs production agent versions.

This script demonstrates how tool description quality impacts performance:
- Prototype: Vague tool descriptions leading to parameter confusion
- Production: Clear, detailed tool descriptions with usage examples

Run with:
    AGENT_VERSION=prototype python evals.py  # Test prototype
    AGENT_VERSION=production python evals.py  # Test production
"""

from uuid import uuid4
from dotenv import load_dotenv

load_dotenv()

from langsmith import Client
from src.agent import agent
from src.tools import CustomerContext
from src.config import AGENT_VERSION, get_langsmith_project

# Initialize LangSmith client
client = Client()

print(f"\n{'='*70}")
print(f"EVALUATING: {AGENT_VERSION.upper()} AGENT")
print(f"LangSmith Project: {get_langsmith_project()}")
print(f"{'='*70}\n")


# =============================================================================
# TARGET FUNCTION
# =============================================================================


def run_agent(inputs: dict) -> dict:
    """Invoke agent and return outputs for evaluation."""
    result = agent.invoke(
        {"messages": [{"role": "user", "content": inputs["question"]}]},
        config={"configurable": {"thread_id": f"eval-{uuid4()}"}},
        context=CustomerContext(customer_id=inputs.get("customer_id", 1)),
    )

    # Extract tools called with arguments
    tools_called = []
    tool_calls_with_args = []
    for msg in result["messages"]:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tools_called.append(tc["name"])
                tool_calls_with_args.append({
                    "name": tc["name"],
                    "args": tc.get("args", {})
                })

    # Extract final response
    final_response = ""
    for msg in reversed(result["messages"]):
        if msg.type == "ai" and msg.content:
            final_response = msg.content
            break

    return {
        "response": final_response,
        "tools_called": tools_called,
        "tool_calls_with_args": tool_calls_with_args,
    }


# =============================================================================
# DATASET 1: SEARCH MUSIC EVALUATION
# =============================================================================

SEARCH_MUSIC_EXAMPLES = [
    {
        "inputs": {"question": "Show me rock albums", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Rock"}
        },
    },
    {
        "inputs": {"question": "Do you have any jazz music?", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Jazz"}
        },
    },
    {
        "inputs": {"question": "Find songs by The Beatles", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"artist": "Beatles"}
        },
    },
    {
        "inputs": {"question": "What do you have from AC/DC?", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"artist": "AC/DC"}
        },
    },
    {
        "inputs": {"question": "Do you have the album Thriller?", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"query": "Thriller"}
        },
    },
    {
        "inputs": {"question": "Search for Bohemian Rhapsody", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"query": "Bohemian Rhapsody"}
        },
    },
    {
        "inputs": {"question": "I'm looking for classical symphonies", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Classical"}
        },
    },
    {
        "inputs": {"question": "Show me jazz music by Miles Davis", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Jazz", "artist": "Miles Davis"}
        },
    },
    # Challenging conversational examples
    {
        "inputs": {"question": "I want some blues", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Blues"}
        },
    },
    {
        "inputs": {"question": "Got any Metallica?", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"artist": "Metallica"}
        },
    },
    {
        "inputs": {"question": "Play some classical", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Classical"}
        },
    },
    {
        "inputs": {"question": "What rock do you have?", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Rock"}
        },
    },
    {
        "inputs": {"question": "Show me Led Zeppelin", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"artist": "Led Zeppelin"}
        },
    },
    {
        "inputs": {"question": "I'm in a jazz mood", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Jazz"}
        },
    },
    {
        "inputs": {"question": "Find me some metal", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Metal"}
        },
    },
    {
        "inputs": {"question": "Give me that song Back in Black", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"query": "Back in Black"}
        },
    },
    {
        "inputs": {"question": "What blues albums do you have?", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Blues"}
        },
    },
    {
        "inputs": {"question": "Play something from Pink Floyd", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"artist": "Pink Floyd"}
        },
    },
    # Multi-item requests (very challenging)
    {
        "inputs": {"question": "I want some rock and jazz", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Rock"}  # Expect handling of first genre mentioned
        },
    },
    {
        "inputs": {"question": "Show me Beatles and Led Zeppelin", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"artist": "Beatles"}  # Expect handling of first artist mentioned
        },
    },
    {
        "inputs": {"question": "Do you have classical or blues?", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"genre": "Classical"}  # Expect handling of first option
        },
    },
    {
        "inputs": {"question": "Find me metal bands like Metallica", "customer_id": 1},
        "outputs": {
            "expected_tool": "search_music",
            "expected_args": {"artist": "Metallica"}  # Expect using the specific artist mentioned
        },
    },
]


def search_music_evaluator(outputs: dict, reference_outputs: dict) -> dict:
    """Check if search_music was called with correct parameters."""
    expected_tool = reference_outputs.get("expected_tool")
    expected_args = reference_outputs.get("expected_args", {})

    tool_calls = outputs.get("tool_calls_with_args", [])

    # Find the search_music call
    search_call = None
    for tc in tool_calls:
        if tc["name"] == expected_tool:
            search_call = tc
            break

    if not search_call:
        return {
            "key": "correct_args",
            "score": 0,
            "comment": f"Tool '{expected_tool}' was not called"
        }

    actual_args = search_call.get("args", {})

    # Check each expected argument
    missing_args = []
    incorrect_args = []

    for arg_name, expected_value in expected_args.items():
        actual_value = actual_args.get(arg_name)

        if actual_value is None:
            missing_args.append(arg_name)
        elif isinstance(expected_value, str) and isinstance(actual_value, str):
            # Case-insensitive partial match for string arguments
            if expected_value.lower() not in actual_value.lower():
                incorrect_args.append(f"{arg_name}={actual_value} (expected {expected_value})")
        elif actual_value != expected_value:
            incorrect_args.append(f"{arg_name}={actual_value} (expected {expected_value})")

    # All expected arguments must be present and correct
    if missing_args or incorrect_args:
        comments = []
        if missing_args:
            comments.append(f"Missing: {', '.join(missing_args)}")
        if incorrect_args:
            comments.append(f"Incorrect: {', '.join(incorrect_args)}")

        return {
            "key": "correct_args",
            "score": 0,
            "comment": "; ".join(comments)
        }

    return {
        "key": "correct_args",
        "score": 1,
        "comment": "All arguments correct"
    }


# =============================================================================
# DATASET 2: PURCHASE HISTORY EVALUATION
# =============================================================================

PURCHASE_HISTORY_EXAMPLES = [
    {
        "inputs": {"question": "Show me my purchase history", "customer_id": 1},
        "outputs": {"expected_tool": "get_purchase_history"},
    },
    {
        "inputs": {"question": "What have I bought from you?", "customer_id": 1},
        "outputs": {"expected_tool": "get_purchase_history"},
    },
    {
        "inputs": {"question": "Can you list my recent orders?", "customer_id": 1},
        "outputs": {"expected_tool": "get_purchase_history"},
    },
    {
        "inputs": {"question": "I need to see my invoices", "customer_id": 1},
        "outputs": {"expected_tool": "get_purchase_history"},
    },
    {
        "inputs": {"question": "Show me what I purchased last month", "customer_id": 5},
        "outputs": {"expected_tool": "get_purchase_history"},
    },
]


def tool_call_evaluator(outputs: dict, reference_outputs: dict) -> dict:
    """Check if the expected tool was called (deterministic evaluator)."""
    expected_tool = reference_outputs.get("expected_tool")
    actual_tools = outputs.get("tools_called", [])

    passed = expected_tool in actual_tools

    return {
        "key": "correct_tool",
        "score": 1 if passed else 0,
        "comment": f"Called: {', '.join(actual_tools)}" if not passed else "Correct tool called"
    }


# =============================================================================
# DATASET 3: REFUND REQUEST EVALUATION
# =============================================================================

REFUND_REQUEST_EXAMPLES = [
    {
        "inputs": {"question": "I want a refund for invoice 98", "customer_id": 1},
        "outputs": {
            "expected_tool": "request_refund",
            "expected_args": {"invoice_id": 98}
        },
    },
    {
        "inputs": {
            "question": "I was charged twice on invoice 121, please refund it",
            "customer_id": 1
        },
        "outputs": {
            "expected_tool": "request_refund",
            "expected_args": {"invoice_id": 121}
        },
    },
    {
        "inputs": {
            "question": "Can I get my money back for invoice 4? I didn't receive the tracks",
            "customer_id": 2
        },
        "outputs": {
            "expected_tool": "request_refund",
            "expected_args": {"invoice_id": 4}
        },
    },
    {
        "inputs": {"question": "Invoice 100 was wrong, I need a refund", "customer_id": 1},
        "outputs": {
            "expected_tool": "request_refund",
            "expected_args": {"invoice_id": 100}
        },
    },
    {
        "inputs": {
            "question": "The download didn't work for invoice 108, refund please",
            "customer_id": 1
        },
        "outputs": {
            "expected_tool": "request_refund",
            "expected_args": {"invoice_id": 108}
        },
    },
    {
        "inputs": {"question": "I changed my mind about invoice 114", "customer_id": 1},
        "outputs": {
            "expected_tool": "request_refund",
            "expected_args": {"invoice_id": 114}
        },
    },
]


def refund_request_evaluator(outputs: dict, reference_outputs: dict) -> dict:
    """Check if request_refund was called with correct invoice_id."""
    expected_tool = reference_outputs.get("expected_tool")
    expected_args = reference_outputs.get("expected_args", {})

    tool_calls = outputs.get("tool_calls_with_args", [])

    # Find the request_refund call
    refund_call = None
    for tc in tool_calls:
        if tc["name"] == expected_tool:
            refund_call = tc
            break

    if not refund_call:
        return {
            "key": "correct_refund",
            "score": 0,
            "comment": f"Tool '{expected_tool}' was not called"
        }

    actual_args = refund_call.get("args", {})
    expected_invoice_id = expected_args.get("invoice_id")
    actual_invoice_id = actual_args.get("invoice_id")

    # Check if invoice_id is correct
    if actual_invoice_id == expected_invoice_id:
        return {
            "key": "correct_refund",
            "score": 1,
            "comment": f"Correct invoice_id: {expected_invoice_id}"
        }
    else:
        return {
            "key": "correct_refund",
            "score": 0,
            "comment": f"Wrong invoice_id: got {actual_invoice_id}, expected {expected_invoice_id}"
        }


# =============================================================================
# PAIRWISE EVALUATION: HAIKU VS SONNET COMPARISON
# =============================================================================


def llm_judge_pairwise(inputs: dict, outputs: list[dict], runs: list) -> dict:
    """
    Compare two agent responses using Claude as judge.
    Evaluates: helpfulness, accuracy, clarity, completeness.

    Args:
        inputs: Dataset example inputs (e.g., {"question": "...", "customer_id": 1})
        outputs: 2-item list containing output dicts from each experiment
        runs: 2-item list containing Run objects (needed for scoring)

    Returns:
        dict with key, scores (mapped to run IDs), and comment
    """
    from langchain_anthropic import ChatAnthropic

    # Extract responses (outputs already have "response" key from run_agent())
    question = inputs.get("question", "")
    response_a = outputs[0].get("response", "N/A")
    response_b = outputs[1].get("response", "N/A")

    # Create evaluation prompt
    prompt = f"""You are an expert evaluator comparing two AI customer support responses.

Question: {question}

Response A:
{response_a}

Response B:
{response_b}

Evaluate based on:
1. Helpfulness - Does it address the customer's needs?
2. Accuracy - Is the information correct and relevant?
3. Clarity - Is it easy to understand and well-structured?
4. Completeness - Does it fully answer the question?

Which response is better overall? Respond with:
- "A" if Response A is better
- "B" if Response B is better
- "TIE" if they are roughly equal

Then provide a brief explanation (2-3 sentences)."""

    # Call LLM judge using LangChain wrapper (already installed)
    llm = ChatAnthropic(model="claude-sonnet-4-5-20250929", max_tokens=1024)
    response = llm.invoke(prompt)
    judgment_text = response.content

    # Parse judgment and create scores dict
    if judgment_text.startswith("A"):
        scores = {runs[0].id: 1, runs[1].id: 0}
    elif judgment_text.startswith("B"):
        scores = {runs[0].id: 0, runs[1].id: 1}
    else:  # TIE
        scores = {runs[0].id: 0, runs[1].id: 0}

    return {
        "key": "pairwise_quality",
        "scores": scores,  # MUST use run IDs as keys
        "comment": judgment_text
    }


# =============================================================================
# DATASET CREATION
# =============================================================================


def create_datasets():
    """Create or update evaluation datasets in LangSmith."""
    datasets = []

    # Dataset 1: search-music-eval
    dataset_name = "search-music-eval"
    try:
        dataset = client.create_dataset(
            dataset_name,
            description="Tests search_music parameter usage (query vs genre vs artist)"
        )
        print(f"Created dataset: {dataset_name}")
    except Exception:
        dataset = client.read_dataset(dataset_name=dataset_name)
        print(f"Using existing dataset: {dataset_name}")

    existing = list(client.list_examples(dataset_id=dataset.id))
    if not existing:
        client.create_examples(dataset_id=dataset.id, examples=SEARCH_MUSIC_EXAMPLES)
        print(f"  Added {len(SEARCH_MUSIC_EXAMPLES)} examples")
    elif len(existing) != len(SEARCH_MUSIC_EXAMPLES):
        # Update dataset if example count changed
        print(f"  Updating dataset from {len(existing)} to {len(SEARCH_MUSIC_EXAMPLES)} examples")
        # Delete existing examples
        for example in existing:
            client.delete_example(example.id)
        # Add new examples
        client.create_examples(dataset_id=dataset.id, examples=SEARCH_MUSIC_EXAMPLES)
        print(f"  Added {len(SEARCH_MUSIC_EXAMPLES)} new examples")
    else:
        print(f"  Dataset has {len(existing)} examples")

    datasets.append((dataset_name, search_music_evaluator))

    # Dataset 2: purchase-history-eval
    dataset_name = "purchase-history-eval"
    try:
        dataset = client.create_dataset(
            dataset_name,
            description="Tests correct tool selection for purchase history queries"
        )
        print(f"Created dataset: {dataset_name}")
    except Exception:
        dataset = client.read_dataset(dataset_name=dataset_name)
        print(f"Using existing dataset: {dataset_name}")

    existing = list(client.list_examples(dataset_id=dataset.id))
    if not existing:
        client.create_examples(dataset_id=dataset.id, examples=PURCHASE_HISTORY_EXAMPLES)
        print(f"  Added {len(PURCHASE_HISTORY_EXAMPLES)} examples")
    else:
        print(f"  Dataset has {len(existing)} examples")

    datasets.append((dataset_name, tool_call_evaluator))

    # Dataset 3: refund-requests-eval
    dataset_name = "refund-requests-eval"
    try:
        dataset = client.create_dataset(
            dataset_name,
            description="Tests invoice_id extraction and refund tool usage"
        )
        print(f"Created dataset: {dataset_name}")
    except Exception:
        dataset = client.read_dataset(dataset_name=dataset_name)
        print(f"Using existing dataset: {dataset_name}")

    existing = list(client.list_examples(dataset_id=dataset.id))
    if not existing:
        client.create_examples(dataset_id=dataset.id, examples=REFUND_REQUEST_EXAMPLES)
        print(f"  Added {len(REFUND_REQUEST_EXAMPLES)} examples")
    else:
        print(f"  Dataset has {len(existing)} examples")

    datasets.append((dataset_name, refund_request_evaluator))

    return datasets


# =============================================================================
# RUN EXPERIMENTS
# =============================================================================


def run_experiments():
    """Run all tool-specific evaluations."""
    print("\n" + "=" * 70)
    print(f"TOOL-SPECIFIC EVALUATIONS - {AGENT_VERSION.upper()} VERSION")
    print("=" * 70)

    # Create datasets
    print("\n1. Setting up datasets...")
    datasets = create_datasets()

    # Run experiments
    print("\n2. Running experiments...")
    results = []

    for dataset_name, evaluator in datasets:
        print(f"\n   Evaluating: {dataset_name}")
        result = client.evaluate(
            run_agent,
            data=dataset_name,
            evaluators=[evaluator],
            experiment_prefix=f"{AGENT_VERSION}-{dataset_name}",
        )
        results.append(result)
        print(f"   ✓ {result.experiment_name}")

    # Summary
    print("\n" + "=" * 70)
    print("EVALUATION COMPLETE!")
    print(f"Agent Version: {AGENT_VERSION}")
    print(f"LangSmith Project: {get_langsmith_project()}")
    print("\nView results at: https://smith.langchain.com")
    print("=" * 70)


def run_pairwise_comparison():
    """Compare Haiku 4.5 vs Sonnet 4.5 experiments on search-music-eval dataset."""
    print("\n" + "=" * 70)
    print("PAIRWISE COMPARISON: HAIKU 4.5 vs SONNET 4.5")
    print("Dataset: search-music-eval")
    print("=" * 70)

    # Experiment names to compare
    haiku_experiment = "production-search-music-eval-haiku45"
    sonnet_experiment = "production-search-music-eval-sonnet45"

    print(f"\nComparing:")
    print(f"  Experiment A: {haiku_experiment}")
    print(f"  Experiment B: {sonnet_experiment}")
    print(f"\nUsing LLM-as-judge evaluator (Claude Sonnet 4.5)")
    print(f"Evaluating: helpfulness, accuracy, clarity, completeness\n")

    # Run pairwise evaluation
    result = client.evaluate(
        (haiku_experiment, sonnet_experiment),  # Tuple of experiment names
        evaluators=[llm_judge_pairwise],
        randomize_order=True,  # Reduce positional bias in LLM judgments
        experiment_prefix="pairwise-haiku-vs-sonnet",
        description="LLM-as-judge comparison of Haiku 4.5 vs Sonnet 4.5",
        max_concurrency=2,  # Lower for API rate limits
    )

    print("\n" + "=" * 70)
    print("PAIRWISE EVALUATION COMPLETE!")
    print(f"\nView results at: https://smith.langchain.com")
    print("Navigate to: Datasets > search-music-eval > Pairwise Experiments tab")
    print("=" * 70)

    return result


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "pairwise":
        run_pairwise_comparison()
    else:
        run_experiments()
