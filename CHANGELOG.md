# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2024-XX-XX

### Added
- Initial release
- Conversion audit: Detects "Zombie" actions (enabled but 0 conversions)
- Attribution model check: Identifies legacy Last Click attribution
- Auto-tagging verification: Checks if Auto-tagging is enabled
- Markdown report generation
- Support for custom Jinja2 templates
- Environment variable configuration support

### Features
- CLI tool: `ga-audit` command
- Configurable output directory
- Custom template support
- Google Ads API integration

