from weasyprint import HTML
from jinja2 import Template

PDF_TEMPLATE = """<html><body><h1>{{ title }}</h1><div>{{ body }}</div>{% for img in images %}<img src="data:image/png;base64,{{ img }}"/>{% endfor %}</body></html>"""

def render_pdf(title: str, body_html: str, images_base64: list) -> bytes:
    tpl = Template(PDF_TEMPLATE)
    html = tpl.render(title=title, body=body_html, images=images_base64 or [])
    pdf_bytes = HTML(string=html).write_pdf()
    return pdf_bytes
