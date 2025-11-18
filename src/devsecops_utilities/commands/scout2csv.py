"""Convert ScoutSuite AWS security scan results to CSV format."""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

try:
    import pandas as pd
except ImportError:
    pd = None


def parse_scoutsuite_file(file_path: Path, logger: logging.Logger) -> List[Dict[str, Any]]:
    """
    Parse a single ScoutSuite results file.

    Args:
        file_path: Path to ScoutSuite results file
        logger: Logger instance

    Returns:
        List of finding dictionaries
    """
    findings = []

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            all_lines = f.readlines()

        if len(all_lines) < 2:
            logger.warning(f"File {file_path} has insufficient lines")
            return findings

        # ScoutSuite results have JSON on line 2
        json_string = all_lines[1]
        json_object = json.loads(json_string)

        folder_name = str(file_path.parent.name) if file_path.parent.name != "." else "."
        account_id = json_object.get("account_id", "unknown")

        logger.info(f"Processing account: {account_id} from {file_path}")

        # Parse findings from services
        for service in json_object.get("services", {}).values():
            for finding in service.get("findings", {}).values():
                if finding.get("flagged_items", 0) > 0:
                    findings.append(
                        {
                            "folder_name": folder_name,
                            "account_id": account_id,
                            "service": finding.get("service", "unknown"),
                            "title": finding.get("description", ""),
                            "rationale": finding.get("rationale", ""),
                            "level": finding.get("level", ""),
                            "remediation": finding.get("remediation", ""),
                            "checked_items": finding.get("checked_items", 0),
                            "flagged_items": finding.get("flagged_items", 0),
                            "items": finding.get("items", []),
                        }
                    )

        logger.info(f"Found {len(findings)} flagged findings in {file_path}")

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON in {file_path}: {e}")
    except Exception as e:
        logger.error(f"Error processing {file_path}: {e}")

    return findings


def main(args, logger: logging.Logger) -> int:
    """
    Main function for scout2csv command.

    Args:
        args: Parsed command-line arguments
        logger: Logger instance

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    if pd is None:
        logger.error("pandas is required for scout2csv command. Install with: pip install pandas")
        return 1

    search_path = Path(args.path)
    if not search_path.exists():
        logger.error(f"Path does not exist: {search_path}")
        return 1

    logger.info(f"Searching for ScoutSuite results in: {search_path}")
    logger.debug(f"Pattern: {args.pattern}")

    # Find all matching files
    results = list(search_path.rglob(args.pattern))

    if not results:
        logger.warning(f"No files matching pattern '{args.pattern}' found in {search_path}")
        return 1

    logger.info(f"Found {len(results)} ScoutSuite result file(s)")

    # Parse all files
    all_findings = []
    for result_file in results:
        findings = parse_scoutsuite_file(result_file, logger)
        all_findings.extend(findings)

    if not all_findings:
        logger.warning("No flagged findings found in any files")
        return 1

    # Convert to DataFrame and save
    df = pd.DataFrame(all_findings)
    logger.info(f"Total flagged findings: {len(df)}")

    # Save to CSV
    output_path = Path(args.output)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    logger.info(f"Results saved to: {output_path}")

    # Print summary
    if logger.level <= logging.INFO:
        print(f"\nSummary:")
        print(f"  Total findings: {len(df)}")
        print(f"  Unique accounts: {df['account_id'].nunique()}")
        print(f"  Services affected: {df['service'].nunique()}")
        print(f"\nFindings by severity:")
        for level, count in df["level"].value_counts().items():
            print(f"  {level}: {count}")

    return 0
