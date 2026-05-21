from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
import uvicorn

import imgkit
import win32ui
from PIL import Image, ImageWin
import tempfile
from datetime import datetime

# =========================
# APP INIT
# =========================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# FIX OPTIONS ERROR
@app.middleware("http")
async def handle_options(request: Request, call_next):
    if request.method == "OPTIONS":
        return Response(
            content="ok",
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "*",
                "Access-Control-Allow-Headers": "*",
            },
        )
    return await call_next(request)

# =========================
# CONFIG
# =========================
PRINTER = "TVS-E RP 3230"
WKHTML_PATH = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltoimage.exe"

# =========================
# HTML DESIGN (🔥 PERFECT)
# =========================
def generate_html(data):

    from datetime import datetime

    items_html = ""
    subtotal = 0
    gst_total = 0

    for item in data.get("items", []):
        name = item.get("name", "")
        qty = float(item.get("qty", 0))
        price = float(item.get("price", 0))
        gst = float(item.get("gst", 0))

        amount = qty * price
        subtotal += amount

        gst_amt = (amount * gst) / (100 + gst) if gst else 0
        gst_total += gst_amt

        items_html += f"""
        <tr>
            <td class="item">{name}</td>
            <td class="qty">{int(qty)}</td>
            <td class="price">{price:.2f}</td>
            <td class="total">{amount:.2f}</td>
        </tr>
        """

    cgst = gst_total / 2
    sgst = gst_total / 2
    now = datetime.now()

    return f"""
<html>
<head>
<meta charset="UTF-8">

<style>

body {{
    font-family: monospace;
    width: 72mm;
    margin: 0;
    padding: 2mm;
    font-size: 16px;
    color: #000;
}}

/* CENTER */
.center {{
    text-align: center;
}}

h2 {{
    margin: 2px 0;
    font-size: 22px;
}}

/* HEADER ROW FIX (NO WRAP ISSUE) */
.top-row {{
    display: table;
    width: 100%;
    font-size: 14px;
    margin: 2px 0;
}}

.top-row .left,
.top-row .right {{
    display: table-cell;
    width: 50%;
    white-space: nowrap;
}}

.left {{
    text-align: left;
}}

.right {{
    text-align: right;
}}

.label {{
    font-weight: bold;
}}

hr {{
    border: none;
    border-top: 1px solid #000;
    margin: 5px 0;
}}

/* TABLE */
table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
}}

th {{
    text-align: left;
    border-bottom: 1px solid #000;
    padding: 4px 0;
}}

td {{
    padding: 3px 0;
}}

.item {{
    width: 40%;
    font-size: 12px;
    word-break: break-word;
    line-height: 1.4;
    white-space: normal;
}}
.qty {{
    width: 15%;
    text-align: center;
}}

.price {{
    width: 20%;
    text-align: right;
}}

.total {{
    width: 25%;
    text-align: right;
}}

/* TOTAL SECTION (RIGHT ALIGN FIX) */
.total-block {{
    width: 100%;
    font-size: 15px;
}}

.total-row {{
    display: table;
    width: 100%;
    margin: 2px 0;
}}

.total-row span {{
    display: table-cell;
}}

.total-row span:first-child {{
    text-align: left;
}}

.total-row span:last-child {{
    text-align: right;
}}

.bold {{
    font-weight: bold;
}}

</style>
</head>

<body>

<!-- HEADER -->
<div class="center">
    <h2>HARI GROUPS</h2>
    <div>ABC Street, Alangulam</div>
    <div>Mobile: 9876543210</div>
</div>

<hr>

<div class="top-row">
    <div class="left"><b>Inv:</b> {data.get("bill_no")}</div>
    <div class="right"><b>Cus:</b> {data.get("customer_name","Walk-in")}</div>
</div>

<div class="top-row">
    <div class="left"><b>Pay:</b> {data.get("payment_mode")}</div>
    <div class="right"><b>Type:</b> {data.get("order_type")}</div>
</div>

<div class="top-row">
    <div class="left"><b>Date:</b> {now.strftime("%d-%m-%Y")}</div>
    <div class="right"><b>Time:</b> {now.strftime("%I:%M %p")}</div>
</div>

<hr>

<div class="center bold">
    {data.get("category","")}
</div>

<hr>

<table>
<thead>
<tr>
    <th>Item</th>
    <th style="text-align:center;">Qty</th>
    <th style="text-align:right;">Price</th>
    <th style="text-align:right;">Total</th>
</tr>
</thead>
<tbody>
    {items_html}
</tbody>
</table>

<hr>

<!-- TOTALS -->
<div class="total-block">

    <div class="total-row">
        <span>Subtotal</span>
        <span>{subtotal:.2f}</span>
    </div>

    <div class="total-row">
        <span>SGST</span>
        <span>{sgst:.2f}</span>
    </div>

    <div class="total-row">
        <span>CGST</span>
        <span>{cgst:.2f}</span>
    </div>

    <hr>

    <div class="total-row bold">
        <span>TOTAL</span>
        <span>{subtotal:.2f}</span>
    </div>

</div>

<hr>

<div class="center">
    Thank You Visit Again
</div>

</body>
</html>
"""
# =========================
# PRINT FUNCTION
# =========================
def print_bill(data):

    html = generate_html(data)

    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".png")

    config = imgkit.config(wkhtmltoimage=WKHTML_PATH)

    options = {
        "width": "300",
        "zoom": "3.0",  # 🔥 BIG SIZE FIX
        "encoding": "UTF-8"
    }

    imgkit.from_string(html, temp_file.name, config=config, options=options)

    image = Image.open(temp_file.name)

    hdc = win32ui.CreateDC()
    hdc.CreatePrinterDC(PRINTER)

    printer_width = hdc.GetDeviceCaps(8)
    printer_height = int(image.height * (printer_width / image.width))

    hdc.StartDoc("Bill")
    hdc.StartPage()

    dib = ImageWin.Dib(image)
    dib.draw(hdc.GetHandleOutput(), (0, 0, printer_width, printer_height))

    hdc.EndPage()
    hdc.EndDoc()
    hdc.DeleteDC()


# =========================
# API
# =========================
@app.post("/print")
async def print_api(request: Request):
    try:
        data = await request.json()

        print_bill(data)

        return {"status": True}

    except Exception as e:
        return {"status": False, "error": str(e)}


# =========================
# RUN
# =========================
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)