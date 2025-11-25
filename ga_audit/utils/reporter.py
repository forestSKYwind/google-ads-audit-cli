from jinja2 import Environment, FileSystemLoader, select_autoescape
import os
from datetime import datetime

class ReportGenerator:
    def __init__(self, output_dir="reports", template_dir=None):
        """
        Initialize the ReportGenerator.
        
        Args:
            output_dir (str): Directory to save generated reports.
            template_dir (str, optional): Directory containing Jinja2 templates.
                                          Defaults to 'src/templates' relative to this file.
        """
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        if template_dir is None:
            # Default to 'src/templates'
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.template_dir = os.path.join(base_path, 'templates')
        else:
            self.template_dir = template_dir

        # Setup Jinja2 Environment
        self.env = Environment(
            loader=FileSystemLoader(self.template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )

    def generate_report(self, data, template_name="audit_report.md", filename=None):
        """
        Generates a report using the specified template and data.
        
        Args:
            data (dict): Context data to pass to the template.
                         Must include 'customer_id' and 'findings' at minimum.
            template_name (str): Name of the template file in template_dir.
            filename (str, optional): Output filename. If None, auto-generated.
        """
        
        # Pre-process findings to add icons
        if 'findings' in data:
            for f in data['findings']:
                if f.get('level') == 'CRITICAL':
                    f['icon'] = '🔴'
                elif f.get('level') == 'WARNING':
                    f['icon'] = '🟠'
                elif f.get('level') == 'OPPORTUNITY':
                    f['icon'] = '🔵'
                else:
                    f['icon'] = 'ℹ️'
        
        # Add common context
        data.setdefault('date', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        try:
            template = self.env.get_template(template_name)
            report_content = template.render(**data)
            
            if not filename:
                cid = data.get('customer_id', 'unknown')
                date_str = datetime.now().strftime('%Y%m%d')
                # Guess extension based on template name
                ext = ".md" if template_name.endswith(".md") else ".html" if template_name.endswith(".html") else ".txt"
                filename = f"{self.output_dir}/report_{cid}_{date_str}{ext}"
            else:
                # Ensure it goes to output_dir if not absolute path
                if not os.path.isabs(filename):
                    filename = os.path.join(self.output_dir, filename)
            
            with open(filename, "w") as f:
                f.write(report_content)
            
            print(f"Report saved to: {filename}")
            return filename

        except Exception as e:
            print(f"Error generating report: {e}")
            raise
