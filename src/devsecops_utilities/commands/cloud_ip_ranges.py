"""Download IP ranges from cloud providers (AWS, Azure, GCP, Oracle)."""

import datetime
import json
import logging
from pathlib import Path
from typing import Dict, List

try:
    import requests
except ImportError:
    requests = None


# Cloud provider configurations
CLOUD_PROVIDERS = {
    "aws": {
        "name": "AWS",
        "url": "https://ip-ranges.amazonaws.com/ip-ranges.json",
        "filename": "aws-ip-ranges.json",
    },
    "azure": {
        "name": "Azure",
        "url": "https://download.microsoft.com/download/7/1/D/71D86715-5596-4529-9B13-DA13A5DE5B63/ServiceTags_Public_20221226.json",
        "filename": "azure-ip-ranges.json",
    },
    "gcp": {
        "name": "GCP",
        "url": "https://www.gstatic.com/ipranges/cloud.json",
        "filename": "gcp-ip-ranges.json",
    },
    "oracle": {
        "name": "Oracle",
        "url": "https://docs.oracle.com/iaas/tools/public_ip_ranges.json",
        "filename": "oracle-ip-ranges.json",
    },
}


def download_ip_ranges(provider: str, config: Dict[str, str], logger: logging.Logger) -> Dict:
    """
    Download IP ranges for a specific cloud provider.

    Args:
        provider: Provider key (aws, azure, gcp, oracle)
        config: Provider configuration dictionary
        logger: Logger instance

    Returns:
        Downloaded IP ranges as dictionary
    """
    logger.info(f"Downloading {config['name']} IP ranges...")

    try:
        response = requests.get(config["url"], timeout=30)
        response.raise_for_status()

        # Try to parse as JSON
        try:
            data = response.json()
        except json.JSONDecodeError:
            # If not JSON, use text
            data = response.text

        logger.info(f"Successfully downloaded {config['name']} IP ranges")
        return data

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to download {config['name']} IP ranges: {e}")
        raise


def save_ip_ranges(
    data: Dict,
    provider: str,
    config: Dict[str, str],
    output_dir: Path,
    use_timestamp: bool,
    logger: logging.Logger,
) -> Path:
    """
    Save IP ranges to a file.

    Args:
        data: IP ranges data
        provider: Provider key
        config: Provider configuration
        output_dir: Output directory path
        use_timestamp: Whether to add timestamp to filename
        logger: Logger instance

    Returns:
        Path to saved file
    """
    filename = config["filename"]

    if use_timestamp:
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{timestamp}-{filename}"

    output_path = output_dir / filename

    try:
        with open(output_path, "w", encoding="utf-8") as f:
            if isinstance(data, dict):
                json.dump(data, f, indent=2)
            else:
                f.write(str(data))

        logger.info(f"Saved {config['name']} IP ranges to: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Failed to save {config['name']} IP ranges: {e}")
        raise


def main(args, logger: logging.Logger) -> int:
    """
    Main function for cloud-ips command.

    Args:
        args: Parsed command-line arguments
        logger: Logger instance

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    if requests is None:
        logger.error("requests library is required. Install with: pip install requests")
        return 1

    # Determine which providers to download
    providers_to_download = []
    if "all" in args.providers:
        providers_to_download = list(CLOUD_PROVIDERS.keys())
    else:
        providers_to_download = args.providers

    logger.info(f"Downloading IP ranges for: {', '.join([CLOUD_PROVIDERS[p]['name'] for p in providers_to_download])}")

    # Create output directory if it doesn't exist
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    use_timestamp = not args.no_timestamp
    successful = 0
    failed = 0

    # Download and save each provider
    for provider in providers_to_download:
        config = CLOUD_PROVIDERS[provider]
        try:
            data = download_ip_ranges(provider, config, logger)
            save_ip_ranges(data, provider, config, output_dir, use_timestamp, logger)
            successful += 1
        except Exception as e:
            logger.error(f"Failed to process {config['name']}: {e}")
            failed += 1

    # Summary
    logger.info(f"\nDownload complete: {successful} successful, {failed} failed")

    return 0 if failed == 0 else 1
