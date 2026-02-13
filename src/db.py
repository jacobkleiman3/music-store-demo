"""Database layer for the music store."""

import sqlite3
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent.parent / "Chinook.db"


def get_connection() -> sqlite3.Connection:
    """Get a database connection with row factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def search_tracks(
    query: str,
    genre: Optional[str] = None,
    artist: Optional[str] = None,
    limit: int = 10,
) -> list[dict]:
    """Search for tracks by name, with optional genre and artist filters."""
    conn = get_connection()

    sql = """
        SELECT
            t.TrackId,
            t.Name as TrackName,
            al.Title as AlbumTitle,
            ar.Name as ArtistName,
            g.Name as GenreName,
            t.UnitPrice
        FROM Track t
        JOIN Album al ON t.AlbumId = al.AlbumId
        JOIN Artist ar ON al.ArtistId = ar.ArtistId
        LEFT JOIN Genre g ON t.GenreId = g.GenreId
        WHERE t.Name LIKE ?
    """
    params = [f"%{query}%"]

    if genre:
        sql += " AND g.Name LIKE ?"
        params.append(f"%{genre}%")

    if artist:
        sql += " AND ar.Name LIKE ?"
        params.append(f"%{artist}%")

    sql += f" LIMIT {limit}"

    cursor = conn.execute(sql, params)
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


def search_albums(
    query: str,
    artist: Optional[str] = None,
    limit: int = 10,
) -> list[dict]:
    """Search for albums by title, with optional artist filter."""
    conn = get_connection()

    sql = """
        SELECT
            al.AlbumId,
            al.Title as AlbumTitle,
            ar.Name as ArtistName,
            COUNT(t.TrackId) as TrackCount
        FROM Album al
        JOIN Artist ar ON al.ArtistId = ar.ArtistId
        LEFT JOIN Track t ON al.AlbumId = t.AlbumId
        WHERE al.Title LIKE ?
    """
    params = [f"%{query}%"]

    if artist:
        sql += " AND ar.Name LIKE ?"
        params.append(f"%{artist}%")

    sql += f" GROUP BY al.AlbumId LIMIT {limit}"

    cursor = conn.execute(sql, params)
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


def search_artists(query: str, limit: int = 10) -> list[dict]:
    """Search for artists by name."""
    conn = get_connection()

    sql = """
        SELECT
            ar.ArtistId,
            ar.Name as ArtistName,
            COUNT(DISTINCT al.AlbumId) as AlbumCount
        FROM Artist ar
        LEFT JOIN Album al ON ar.ArtistId = al.ArtistId
        WHERE ar.Name LIKE ?
        GROUP BY ar.ArtistId
        LIMIT ?
    """

    cursor = conn.execute(sql, [f"%{query}%", limit])
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


def get_albums_by_genre(genre: str, limit: int = 10) -> list[dict]:
    """Get albums in a specific genre."""
    conn = get_connection()

    sql = """
        SELECT DISTINCT
            al.AlbumId,
            al.Title as AlbumTitle,
            ar.Name as ArtistName,
            g.Name as GenreName
        FROM Album al
        JOIN Artist ar ON al.ArtistId = ar.ArtistId
        JOIN Track t ON al.AlbumId = t.AlbumId
        JOIN Genre g ON t.GenreId = g.GenreId
        WHERE g.Name LIKE ?
        LIMIT ?
    """

    cursor = conn.execute(sql, [f"%{genre}%", limit])
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


def get_customer_invoices(customer_id: int, limit: int = 10) -> list[dict]:
    """Get invoices for a specific customer."""
    conn = get_connection()

    sql = """
        SELECT
            i.InvoiceId,
            i.InvoiceDate,
            i.Total,
            i.BillingCity,
            i.BillingCountry,
            COUNT(il.InvoiceLineId) as ItemCount
        FROM Invoice i
        JOIN InvoiceLine il ON i.InvoiceId = il.InvoiceId
        WHERE i.CustomerId = ?
        GROUP BY i.InvoiceId
        ORDER BY i.InvoiceDate DESC
        LIMIT ?
    """

    cursor = conn.execute(sql, [customer_id, limit])
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


def get_invoice_details(invoice_id: int, customer_id: int) -> Optional[dict]:
    """Get details for a specific invoice, including line items.

    Only returns the invoice if it belongs to the specified customer.
    """
    conn = get_connection()

    # First verify the invoice belongs to this customer
    invoice_sql = """
        SELECT
            i.InvoiceId,
            i.InvoiceDate,
            i.Total,
            i.BillingAddress,
            i.BillingCity,
            i.BillingState,
            i.BillingCountry,
            i.BillingPostalCode
        FROM Invoice i
        WHERE i.InvoiceId = ? AND i.CustomerId = ?
    """

    cursor = conn.execute(invoice_sql, [invoice_id, customer_id])
    invoice_row = cursor.fetchone()

    if not invoice_row:
        conn.close()
        return None

    invoice = dict(invoice_row)

    # Get line items
    items_sql = """
        SELECT
            t.Name as TrackName,
            ar.Name as ArtistName,
            al.Title as AlbumTitle,
            il.UnitPrice,
            il.Quantity
        FROM InvoiceLine il
        JOIN Track t ON il.TrackId = t.TrackId
        JOIN Album al ON t.AlbumId = al.AlbumId
        JOIN Artist ar ON al.ArtistId = ar.ArtistId
        WHERE il.InvoiceId = ?
    """

    cursor = conn.execute(items_sql, [invoice_id])
    invoice["items"] = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return invoice


def get_customer_info(customer_id: int) -> Optional[dict]:
    """Get customer information."""
    conn = get_connection()

    sql = """
        SELECT
            c.CustomerId,
            c.FirstName,
            c.LastName,
            c.Email,
            c.City,
            c.Country
        FROM Customer c
        WHERE c.CustomerId = ?
    """

    cursor = conn.execute(sql, [customer_id])
    row = cursor.fetchone()
    conn.close()

    return dict(row) if row else None


def get_genres() -> list[str]:
    """Get all available genres."""
    conn = get_connection()
    cursor = conn.execute("SELECT Name FROM Genre ORDER BY Name")
    results = [row["Name"] for row in cursor.fetchall()]
    conn.close()
    return results
