"""Command-line interface for devsecops_utilities."""

import argparse
import logging
import sys
from typing import List, Optional

from devsecops_utilities import __version__
from devsecops_utilities.commands import (
    cloud_ip_ranges_main,
    scout2csv_main,
    tor_exit_nodes_main,
)
from devsecops_utilities.utils import setup_logger


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure the argument parser.

    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog="devsecops-utils",
        description="DevSecOps Utilities - Security and cloud infrastructure tools",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose (DEBUG) logging",
    )

    parser.add_argument(
        "--log-file",
        type=str,
        help="Path to log file (default: console only)",
    )

    # Create subparsers for commands
    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands",
        required=True,
    )

    # Scout2CSV command
    scout_parser = subparsers.add_parser(
        "scout2csv",
        help="Convert ScoutSuite AWS results to CSV",
        description="Parse ScoutSuite AWS security scan results and convert to CSV format",
    )
    scout_parser.add_argument(
        "-p",
        "--path",
        type=str,
        default=".",
        help="Path to search for ScoutSuite results (default: current directory)",
    )
    scout_parser.add_argument(
        "-o",
        "--output",
        type=str,
        default="tool_output.csv",
        help="Output CSV file path (default: tool_output.csv)",
    )
    scout_parser.add_argument(
        "--pattern",
        type=str,
        default="scoutsuite_results_aws*.js",
        help="File pattern to match (default: scoutsuite_results_aws*.js)",
    )

    # Cloud IP Ranges command
    cloud_parser = subparsers.add_parser(
        "cloud-ips",
        help="Download cloud provider IP ranges",
        description="Download IP ranges from AWS, Azure, GCP, and Oracle cloud providers",
    )
    cloud_parser.add_argument(
        "-p",
        "--providers",
        nargs="+",
        choices=["aws", "azure", "gcp", "oracle", "all"],
        default=["all"],
        help="Cloud providers to download (default: all)",
    )
    cloud_parser.add_argument(
        "-o",
        "--output-dir",
        type=str,
        default=".",
        help="Output directory for IP range files (default: current directory)",
    )
    cloud_parser.add_argument(
        "--no-timestamp",
        action="store_true",
        help="Don't add timestamp to output filenames",
    )

    # Tor Exit Nodes command
    tor_parser = subparsers.add_parser(
        "tor-exits",
        help="Download Tor exit node list",
        description="Download and save current list of Tor exit nodes",
    )
    tor_parser.add_argument(
        "-o",
        "--output",
        type=str,
        help="Output file path (default: <timestamp>_tor_exit_nodes.txt)",
    )
    tor_parser.add_argument(
        "--no-timestamp",
        action="store_true",
        help="Don't add timestamp to output filename",
    )

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """
    Main entry point for the CLI.

    Args:
        argv: Command-line arguments (default: sys.argv[1:])

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logger = setup_logger(level=log_level, log_file=args.log_file)

    try:
        logger.debug(f"Executing command: {args.command}")

        # Route to appropriate command
        if args.command == "scout2csv":
            return scout2csv_main(args, logger)
        elif args.command == "cloud-ips":
            return cloud_ip_ranges_main(args, logger)
        elif args.command == "tor-exits":
            return tor_exit_nodes_main(args, logger)
        else:
            logger.error(f"Unknown command: {args.command}")
            return 1

    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        return 130
    except Exception as e:
        logger.error(f"An error occurred: {e}", exc_info=args.verbose)
        return 1


if __name__ == "__main__":
    sys.exit(main())
