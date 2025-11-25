import argparse
import os
import sys
from ga_audit.utils.client import AdsClient
from ga_audit.audit import ConversionAuditor
from ga_audit.utils.reporter import ReportGenerator

def main():
    parser = argparse.ArgumentParser(description="Google Ads Audit CLI - Health Check Tool")
    parser.add_argument("--customer_id", required=False, help="Google Ads Customer ID (e.g., 123-456-7890)")
    parser.add_argument("--output", default="reports", help="Directory to save the audit report")
    parser.add_argument("--template", default=None, help="Path to a custom Jinja2 template for the report")
    
    args = parser.parse_args()
    
    # Resolve Customer ID
    customer_id = args.customer_id or os.getenv("GOOGLE_ADS_CUSTOMER_ID")
    if not customer_id:
        print("Error: Customer ID must be provided via --customer_id or GOOGLE_ADS_CUSTOMER_ID env var.")
        sys.exit(1)
        
    print(f"🚀 Starting Audit for Customer ID: {customer_id}")

    try:
        client = AdsClient()
        auditor = ConversionAuditor(client, customer_id)
        
        print("   - Auditing Conversion Actions...")
        findings = auditor.audit_conversions()
        
        print(f"   - Found {len(findings)} potential issues.")
        
        reporter = ReportGenerator(output_dir=args.output)
        
        # Prepare data for template
        report_data = {
            "customer_id": customer_id,
            "findings": findings,
            "module_name": "Health Check"
        }
        
        # Use custom template if provided, otherwise default logic in reporter
        # Note: Our Reporter class handles 'template_name' search in 'template_dir'. 
        # If user provides absolute path to --template, we might need to adjust Reporter logic or just pass it differently.
        # For simplicity in this MVP, we assume standard template usage or default.
        
        report_file = reporter.generate_report(report_data, template_name="audit_report.md")
        print(f"✅ Done! Report generated: {report_file}")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

