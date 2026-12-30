"""Creates made-up contract PDFs, including a few bad ones for the quality checks."""
import random
from datetime import date, timedelta
from pathlib import Path

from reportlab.pdfgen import canvas

random.seed(42)
out = Path(__file__).parents[1] / "data" / "sample_contracts"
out.mkdir(parents=True, exist_ok=True)

for i in range(1, 16):
    start = date(2026, 1, 1) + timedelta(days=random.randint(0, 300))
    end = start + timedelta(days=365)
    value = random.randint(10, 500) * 1000
    if i == 13:
        end = start - timedelta(days=1)
    if i == 14:
        value = -value
    lines = [
        f"Contract ID: C{i:03d}" if i != 15 else "Contract ID: C001",
        f"Client Name: Sample Client {random.choice('ABCDE')}",
        f"Start Date: {start}",
        f"End Date: {end}",
        f"Contract Value: {value}",
    ]
    pdf = canvas.Canvas(str(out / f"contract_{i:02d}.pdf"))
    for n, line in enumerate(lines):
        pdf.drawString(72, 750 - 20 * n, line)
    pdf.save()
