# Google Ads Audit CLI

A lightweight command-line tool for "Marketing Scientists" to instantly audit Google Ads accounts for common tracking and health issues.

## Features

- **Conversion Audit**: Detects "Zombie" actions (enabled but 0 conversions) and Legacy Attribution models.
- **Tagging Check**: Verifies if Auto-tagging is enabled (crucial for GCLID).
- **Report Generation**: Outputs a clean Markdown report.

## Installation

```bash
pip install google-ads-audit
```

(Or clone this repo and run `pip install .`)

## Configuration

You need a `google-ads.yaml` file in your home directory or current folder. [See Google Ads API docs](https://developers.google.com/google-ads/api/docs/client-libs/python/configuration) for details.

Copy `google-ads.yaml.example` to `google-ads.yaml` and fill in your credentials.

Alternatively, set environment variables:
- `GOOGLE_ADS_CONFIGURATION_FILE_PATH` - Path to config file
- `GOOGLE_ADS_CUSTOMER_ID` - Customer ID (can also be passed via --customer_id)

## Usage

```bash
ga-audit --customer_id 123-456-7890
```

### Options

- `--customer_id`: Google Ads Customer ID (e.g., 123-456-7890). Can also be set via `GOOGLE_ADS_CUSTOMER_ID` env var.
- `--output`: Directory to save reports (default: `reports/`)
- `--template`: Path to a custom Jinja2 template.

## License

MIT

