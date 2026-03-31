def chunk_generator(data, chunk_size=10):
    """Generator that yields data in chunks for large dataset processing."""
    for i in range(0, len(data), chunk_size):
        yield data[i:i + chunk_size]

def stats_generator(numeric_values):
    """Generator that yields running statistics for a list of numeric values."""
    total = 0
    for i, val in enumerate(numeric_values, 1):
        total += val
        yield {"count": i, "running_mean": round(total / i, 4), "latest": val}
