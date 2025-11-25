import pandas as pd
from src.utils.client import AdsClient

class ConversionAuditor:
    def __init__(self, client: AdsClient, customer_id: str):
        self.client = client
        self.customer_id = customer_id.replace("-", "")
        self.ga_service = client.get_service("GoogleAdsService")

    def get_conversion_actions(self):
        """
        Fetches all conversion actions for the customer.
        Returns a pandas DataFrame with key details.
        """
        query = """
            SELECT
                conversion_action.id,
                conversion_action.name,
                conversion_action.status,
                conversion_action.type,
                conversion_action.category,
                conversion_action.attribution_model_settings.attribution_model,
                conversion_action.attribution_model_settings.data_driven_model_status,
                metrics.conversions,
                metrics.all_conversions,
                metrics.value_per_conversion
            FROM
                conversion_action
            WHERE
                conversion_action.status != 'HIDDEN'
        """
        
        # Note: Metrics in 'conversion_action' resource are lifetime or defined by segments.
        # For a specific date range (e.g., last 30 days), we need to add segments.date in WHERE or standard reporting.
        # However, conversion_action resource reporting implies aggregation. 
        # Let's check recent performance by joining with metrics in a date range.
        
        query_recent = f"""
            SELECT
                conversion_action.id,
                conversion_action.name,
                conversion_action.status,
                conversion_action.type,
                conversion_action.category,
                conversion_action.attribution_model_settings.attribution_model,
                metrics.conversions,
                metrics.conversions_value
            FROM
                conversion_action
            WHERE
                segments.date DURING LAST_30_DAYS
                AND conversion_action.status != 'HIDDEN'
        """

        try:
            stream = self.ga_service.search_stream(
                customer_id=self.customer_id,
                query=query_recent
            )
            
            data = []
            for batch in stream:
                for row in batch.results:
                    ca = row.conversion_action
                    metrics = row.metrics
                    
                    data.append({
                        "id": ca.id,
                        "name": ca.name,
                        "status": ca.status.name,
                        "type": ca.type_.name,
                        "category": ca.category.name,
                        "attribution_model": ca.attribution_model_settings.attribution_model.name,
                        "conversions_30d": metrics.conversions,
                        "value_30d": metrics.conversions_value
                    })
            
            return pd.DataFrame(data)

        except Exception as e:
            print(f"Error fetching conversion actions: {e}")
            return pd.DataFrame()

    def check_auto_tagging(self):
        """
        Checks if auto-tagging is enabled for the customer.
        Returns a finding dict or None.
        """
        query = """
            SELECT
                customer.auto_tagging_enabled
            FROM
                customer
        """
        try:
            stream = self.ga_service.search_stream(
                customer_id=self.customer_id,
                query=query
            )
            for batch in stream:
                for row in batch.results:
                    if not row.customer.auto_tagging_enabled:
                        return {
                            "level": "CRITICAL",
                            "issue": "Auto-tagging Disabled",
                            "description": "Auto-tagging is turned OFF. This breaks GCLID tracking and Google Analytics integration.",
                            "items": []
                        }
            return None
        except Exception as e:
            print(f"Error checking auto-tagging: {e}")
            return None

    def audit_conversions(self):
        """
        Runs a set of checks on the conversion actions and returns a list of findings.
        """
        df = self.get_conversion_actions()
        findings = []
        
        # Check 0: Auto-tagging
        tag_issue = self.check_auto_tagging()
        if tag_issue:
            findings.append(tag_issue)

        if df.empty:
            return findings + [{"level": "CRITICAL", "issue": "No Conversion Actions", "description": "No visible conversion actions found or API error.", "items": []}]

        # Check 1: Zombie Actions (Enabled but 0 conversions in 30 days)
        zombies = df[(df['status'] == 'ENABLED') & (df['conversions_30d'] == 0)]
        if not zombies.empty:
            names = zombies['name'].tolist()
            findings.append({
                "level": "WARNING",
                "issue": "Zombie Conversion Actions",
                "description": f"{len(names)} enabled conversion actions have 0 conversions in the last 30 days.",
                "items": names
            })

        # Check 2: Attribution Model
        # Ideally, we want DATA_DRIVEN. Warn if LAST_CLICK is used on major actions.
        old_school = df[(df['status'] == 'ENABLED') & (df['attribution_model'].str.contains('LAST_CLICK', na=False))]
        if not old_school.empty:
            findings.append({
                "level": "OPPORTUNITY",
                "issue": "Legacy Attribution Model",
                "description": "Some active conversions are still using Last Click attribution.",
                "items": old_school['name'].tolist()
            })
            
        # Check 3: No Primary Conversion ? (Heuristic: if max conversions is very low)
        total_convs = df['conversions_30d'].sum()
        if total_convs < 10:
            findings.append({
                "level": "CRITICAL",
                "issue": "Low Conversion Volume",
                "description": f"Only {total_convs} total conversions tracked in the last 30 days. Data may be insufficient for optimization.",
                "items": []
            })

        return findings

    def generate_report(self, findings):
        """
        Prints a simple markdown report of the findings.
        """
        print("\n## Phase 1: Conversion Audit Report\n")
        if not findings:
            print("✅ No major issues found with Conversion Actions.")
            return

        for f in findings:
            if isinstance(f, str):
                print(f"- {f}")
                continue
                
            icon = "🔴" if f['level'] == "CRITICAL" else "asd" if f['level'] == "WARNING" else "🔵"
            if f['level'] == "WARNING":
                icon = "jgj" # Typo in logic, fixing inline for simplicity or just use text
                icon = "🟠"
            
            print(f"### {icon} {f['issue']} ({f['level']})")
            print(f"{f['description']}")
            if f['items']:
                print("  **Affected Items:**")
                for item in f['items'][:5]: # Limit to 5 to avoid spam
                    print(f"  - {item}")
                if len(f['items']) > 5:
                    print(f"  - ...and {len(f['items'])-5} more.")
            print("")

