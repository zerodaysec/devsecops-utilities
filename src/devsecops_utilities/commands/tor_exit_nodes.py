"""Download list of Tor exit nodes."""

import datetime
import logging
from pathlib import Path

try:
    import requests
except ImportError:
    requests = None


TOR_EXIT_NODES_URL = "https://check.torproject.org/exit-addresses"


def download_tor_exit_nodes(logger: logging.Logger) -> str:
    """
    Download current list of Tor exit nodes.

    Args:
        logger: Logger instance

    Returns:
        Tor exit nodes list as string
    """
    logger.info("Downloading Tor exit node list...")

    try:
        response = requests.get(TOR_EXIT_NODES_URL, timeout=30)
        response.raise_for_status()

        exit_nodes = response.text
        logger.info("Successfully downloaded Tor exit node list")

        return exit_nodes

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to download Tor exit nodes: {e}")
        raise


def save_exit_nodes(
    data: str,
    output_path: Path,
    logger: logging.Logger,
) -> None:
    """
    Save Tor exit nodes to a file.

    Args:
        data: Exit nodes data
        output_path: Output file path
        logger: Logger instance
    """
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(data)

        # Count number of exit addresses
        exit_count = len([line for line in data.splitlines() if line.startswith("ExitAddress")])
        logger.info(f"Saved {exit_count} Tor exit nodes to: {output_path}")

    except Exception as e:
        logger.error(f"Failed to save Tor exit nodes: {e}")
        raise


def main(args, logger: logging.Logger) -> int:
    """
    Main function for tor-exits command.

    Args:
        args: Parsed command-line arguments
        logger: Logger instance

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    if requests is None:
        logger.error("requests library is required. Install with: pip install requests")
        return 1

    # Determine output filename
    if args.output:
        output_path = Path(args.output)
    else:
        filename = "tor_exit_nodes.txt"
        if not args.no_timestamp:
            timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            filename = f"{timestamp}_{filename}"
        output_path = Path(filename)

    try:
        # Download and save
        exit_nodes_data = download_tor_exit_nodes(logger)
        save_exit_nodes(exit_nodes_data, output_path, logger)

        logger.info("Tor exit nodes download complete")
        return 0

    except Exception as e:
        logger.error(f"Failed to download Tor exit nodes: {e}")
        return 1
