from io import BytesIO
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table
from xml.sax.saxutils import escape

DISCLAIMER = ("This is a screening estimate from a student model, not a medical diagnosis. "
              "Please consult a qualified medical professional.")

def build_pdf(name, record_id, date, data, chain_status, tx):
    buf, s = BytesIO(), getSampleStyleSheet()
    rows = [["Patient", name], ["Prediction date", date], ["Result", data["result"]],
            ["Estimated probability", f"{data['probability']}%"], ["Risk category", data["risk"]]]
    rows += [[k.replace("_", " ").capitalize(), "not provided" if v is None else str(v)]
             for k, v in data["inputs"].items()]
    rows += [["Blockchain status", chain_status]]
    SimpleDocTemplate(buf).build([
        Paragraph("AI and Blockchain-Based Diabetes Prediction System", s["Title"]),
        Paragraph(f"Report ID: {record_id}", s["Normal"]), Spacer(1, 12),
        Table(rows, style=[("GRID", (0, 0), (-1, -1), 0.5, "#0d8a8a")], colWidths=[170, 260]),
        Spacer(1, 12), Paragraph(f"Transaction: {escape(tx or 'none')}", s["Normal"]),
        Spacer(1, 12), Paragraph(DISCLAIMER, s["Italic"])])
    return buf.getvalue()
