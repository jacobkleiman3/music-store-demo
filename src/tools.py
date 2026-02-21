"""Tools for the music store support bot."""

from dataclasses import dataclass
from typing import Optional
from langchain.tools import tool, ToolRuntime
from . import db


@dataclass
class CustomerContext:
    """Runtime context containing the authenticated customer's ID."""

    customer_id: int


@tool
def search_music(
    query: str,
    genre: Optional[str] = None,
    artist: Optional[str] = None,
) -> str:
    """Search for music in the store catalog.

    PARAMETER USAGE GUIDE:
    - query: Use for searching SPECIFIC track or album NAMES (e.g., "Thriller", "Bohemian Rhapsody", "Abbey Road")
    - genre: Use when customer asks for a GENRE or music TYPE (e.g., "Rock", "Jazz", "Classical", "Metal")
    - artist: Use when customer asks for music BY an ARTIST (e.g., "Beatles", "Miles Davis", "AC/DC")

    You can combine parameters for precise searches (e.g., genre="Jazz" + artist="Miles Davis").

    Examples:
    - "Show me rock albums" → genre="Rock"
    - "Find Beatles songs" → artist="Beatles"
    - "Do you have Thriller?" → query="Thriller"
    - "Jazz by Miles Davis" → genre="Jazz", artist="Miles Davis"

    Args:
        query: Search term for track or album names
        genre: Optional genre filter (e.g., "Rock", "Jazz", "Classical")
        artist: Optional artist name filter

    Returns:
        A formatted list of matching tracks with album and artist info.
    """
    # Search tracks
    tracks = db.search_tracks(query, genre=genre, artist=artist, limit=10)

    if not tracks:
        # Try searching albums
        albums = db.search_albums(query, artist=artist, limit=10)
        if albums:
            lines = ["Found these albums:"]
            for album in albums:
                lines.append(
                    f"- {album['AlbumTitle']} by {album['ArtistName']} "
                    f"({album['TrackCount']} tracks)"
                )
            return "\n".join(lines)

        # Try searching by genre
        if not genre:
            albums_by_genre = db.get_albums_by_genre(query, limit=10)
            if albums_by_genre:
                lines = [f"Found these {query} albums:"]
                for album in albums_by_genre:
                    lines.append(f"- {album['AlbumTitle']} by {album['ArtistName']}")
                return "\n".join(lines)

        return f"No results found for '{query}'."

    lines = ["Found these tracks:"]
    for track in tracks:
        lines.append(
            f"- {track['TrackName']} by {track['ArtistName']} "
            f"(Album: {track['AlbumTitle']}, Genre: {track['GenreName']}) "
            f"- ${track['UnitPrice']}"
        )

    return "\n".join(lines)


@tool
def get_purchase_history(
    runtime: ToolRuntime[CustomerContext],
) -> str:
    """Get the customer's purchase history.

    Use this when customers ask about:
    - "My purchases" / "my orders"
    - "What I've bought"
    - "My purchase history"
    - "My invoices"

    This returns a summary list of invoices. For details about a specific
    invoice, use get_invoice_details with the invoice ID.

    Returns:
        A list of the customer's recent invoices with dates and totals.
    """
    customer_id = runtime.context.customer_id

    invoices = db.get_customer_invoices(customer_id, limit=10)

    if not invoices:
        return "You have no purchase history."

    lines = ["Your recent purchases:"]
    for inv in invoices:
        lines.append(
            f"- Invoice #{inv['InvoiceId']} on {inv['InvoiceDate'][:10]}: "
            f"${inv['Total']:.2f} ({inv['ItemCount']} items)"
        )

    return "\n".join(lines)


@tool
def get_invoice_details(
    invoice_id: int,
    runtime: ToolRuntime[CustomerContext],
) -> str:
    """Get detailed information for a specific invoice.

    Use this when customers ask about:
    - "What was in invoice #123?"
    - "Show me details for invoice 456"
    - "What did I buy in that order?"

    This returns line items (tracks purchased) for a specific invoice.
    The customer must own this invoice or access will be denied.

    Args:
        invoice_id: The invoice ID to look up

    Returns:
        Detailed information about the invoice including all purchased tracks.
    """
    customer_id = runtime.context.customer_id

    invoice = db.get_invoice_details(invoice_id, customer_id)

    if not invoice:
        return f"Invoice #{invoice_id} not found or doesn't belong to your account."

    lines = [
        f"Invoice #{invoice['InvoiceId']}",
        f"Date: {invoice['InvoiceDate'][:10]}",
        f"Billing Address: {invoice['BillingAddress']}, {invoice['BillingCity']}, "
        f"{invoice['BillingState'] or ''} {invoice['BillingCountry']}",
        f"Total: ${invoice['Total']:.2f}",
        "",
        "Items purchased:",
    ]

    for item in invoice["items"]:
        lines.append(
            f"  - {item['TrackName']} by {item['ArtistName']} "
            f"(${item['UnitPrice']:.2f} x {item['Quantity']})"
        )

    return "\n".join(lines)


@tool
def request_refund(
    invoice_id: int,
    reason: str,
    runtime: ToolRuntime[CustomerContext],
) -> str:
    """Request a refund for a purchase.

    Use this when customers want to:
    - Get money back for a purchase
    - Cancel/return an order
    - Request a refund

    Args:
        invoice_id: The invoice ID to refund
        reason: The reason for the refund request

    Returns:
        Confirmation of the refund request.
    """
    customer_id = runtime.context.customer_id

    # Verify the invoice exists and belongs to this customer
    invoice = db.get_invoice_details(invoice_id, customer_id)

    if not invoice:
        return f"Invoice #{invoice_id} not found or doesn't belong to your account."

    # In a real system, this would process the refund in the database
    return (
        f"Refund request submitted for Invoice #{invoice_id} (${invoice['Total']:.2f}).\n"
        f"Reason: {reason}\n\n"
        "Your request is being sent for approval. We'll get back to you shortly."
    )


# Export all tools
all_tools = [search_music, get_purchase_history, get_invoice_details, request_refund]
