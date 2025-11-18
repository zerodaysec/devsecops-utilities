# DevSecOps Utilities

A collection of command-line utilities for DevSecOps operations, including cloud IP range downloads, Tor exit node lists, and security tool result parsers.

## Features

- **Cloud IP Ranges**: Download IP ranges from AWS, Azure, GCP, and Oracle Cloud
- **Tor Exit Nodes**: Download current list of Tor exit nodes
- **Scout2CSV**: Convert ScoutSuite AWS security scan results to CSV format

## Installation

### From Source

```bash
# Clone the repository
git clone https://github.com/zerodaysec/devsecops-utilities.git
cd devsecops-utilities

# Install in development mode
pip install -e .

# Or install normally
pip install .
```

### Using pip (when published)

```bash
pip install devsecops-utilities
```

## Requirements

- Python 3.8 or higher
- Dependencies (installed automatically):
  - requests >= 2.28.0
  - pandas >= 1.5.0

## Usage

After installation, the `devsecops-utils` command will be available:

```bash
devsecops-utils --help
```

### Commands

#### 1. Cloud IP Ranges

Download IP ranges from major cloud providers.

```bash
# Download all cloud provider IP ranges
devsecops-utils cloud-ips

# Download specific providers
devsecops-utils cloud-ips --providers aws gcp

# Specify output directory
devsecops-utils cloud-ips --output-dir ./cloud-ranges

# Disable timestamp in filenames
devsecops-utils cloud-ips --no-timestamp

# Enable verbose logging
devsecops-utils -v cloud-ips
```

**Supported providers:**
- `aws` - Amazon Web Services
- `azure` - Microsoft Azure
- `gcp` - Google Cloud Platform
- `oracle` - Oracle Cloud Infrastructure
- `all` - All providers (default)

**Note:** For a more comprehensive and regularly updated list, check out: https://github.com/femueller/cloud-ip-ranges

#### 2. Tor Exit Nodes

Download the current list of Tor exit nodes.

```bash
# Download with timestamp
devsecops-utils tor-exits

# Custom output file
devsecops-utils tor-exits --output tor_nodes.txt

# Without timestamp
devsecops-utils tor-exits --no-timestamp

# With verbose logging
devsecops-utils -v tor-exits
```

#### 3. Scout2CSV

Convert ScoutSuite AWS security scan results to CSV format.

```bash
# Process ScoutSuite results in current directory
devsecops-utils scout2csv

# Specify search path
devsecops-utils scout2csv --path ./scoutsuite-results

# Custom output file
devsecops-utils scout2csv --output findings.csv

# Custom file pattern
devsecops-utils scout2csv --pattern "scout*.js"

# With verbose logging
devsecops-utils -v scout2csv
```

### Global Options

```bash
# Show version
devsecops-utils --version

# Enable verbose/debug logging
devsecops-utils -v <command>

# Log to file
devsecops-utils --log-file app.log <command>

# Combine options
devsecops-utils -v --log-file debug.log cloud-ips --providers aws
```

## Development

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/zerodaysec/devsecops-utilities.git
cd devsecops-utilities

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev]"
# Or
pip install -r requirements-dev.txt
```

### Project Structure

```
devsecops-utilities/
├── src/
│   └── devsecops_utilities/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py                 # Main CLI with argparse
│       ├── commands/
│       │   ├── __init__.py
│       │   ├── cloud_ip_ranges.py # Cloud IP ranges command
│       │   ├── scout2csv.py       # Scout2CSV command
│       │   └── tor_exit_nodes.py  # Tor exit nodes command
│       └── utils/
│           ├── __init__.py
│           └── logger.py          # Logging configuration
├── pyproject.toml                 # Package configuration
├── requirements.txt               # Production dependencies
├── requirements-dev.txt           # Development dependencies
└── README.md
```

### Code Quality

```bash
# Format code with black
black src/

# Sort imports with isort
isort src/

# Lint with flake8
flake8 src/

# Type checking with mypy
mypy src/
```

### Running Tests

```bash
# Run tests (when test suite is added)
pytest

# Run with coverage
pytest --cov=devsecops_utilities --cov-report=html
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - see LICENSE file for details

## Authors

DevSecOps Team

## Acknowledgments

- ScoutSuite for AWS security scanning
- Cloud providers for maintaining public IP range lists
- Tor Project for exit node information