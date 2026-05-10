import streamlit as st
import json
import ollama
from pathlib import Path

st.set_page_config(page_title="Staples ATV Sentinel", page_icon="🔴", layout="centered")

# Staples Red Branding & Mobile UI Styles
st.markdown("""
    <style>
    /* Simulate a mobile width container */
    .block-container {
        max-width: 450px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .header-box {
        background-color: #EE3124;
        padding: 15px;
        border-radius: 10px;
        color: white;
        text-align: center;
        font-weight: bold;
        font-size: 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(238, 49, 36, 0.3);
    }
    .badge-in-stock {
        background-color: #28a745;
        color: white;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: bold;
        display: inline-block;
    }
    .badge-pickup {
        background-color: #ffc107;
        color: black;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: bold;
        display: inline-block;
    }
    .pitch-card {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #EE3124;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin-top: 10px;
        font-size: 15px;
        line-height: 1.5;
        color: #333;
    }
    .metric-box {
        text-align: center;
        padding: 15px;
        background-color: #f8f9fa;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        margin-bottom: 20px;
    }
    .metric-value {
        color: #EE3124;
        font-size: 28px;
        font-weight: 800;
        margin-top: 5px;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="header-box">Staples ATV Sentinel</div>', unsafe_allow_html=True)

DB_PATH = Path("app/core/inventory_db.json")

@st.cache_data
def load_inventory():
    if DB_PATH.exists():
        with open(DB_PATH, "r") as f:
            return json.load(f)
    return []

inventory = load_inventory()

if not inventory:
    st.warning("No inventory found. Please run `python scripts/seed_demo_inventory.py` first.")
    st.stop()

# Scan Simulator Dropdown
st.markdown("### 📱 Scan Simulator")
options = {f"[{item['sku']}] {item['name'][:25]}...": item for item in inventory}
selected_key = st.selectbox("Simulate scanning a product UPC/SKU:", list(options.keys()))
item = options[selected_key]

st.divider()

# Product Details & Stock Status
col1, col2 = st.columns([3, 1])
with col1:
    st.markdown(f"**{item['name']}**")
    st.markdown(f"SKU: `{item['sku']}` | **${item['price']:.2f}**")
with col2:
    if "In Stock" in item.get('stock_status', ''):
        st.markdown('<div class="badge-in-stock">✓ In Stock</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="badge-pickup">🏪 Pickup</div>', unsafe_allow_html=True)

# Mocked attachments for demo (Phase 2 logic)
mock_attachment = {
    "name": "TRU RED Premium HDMI Cable",
    "price": 19.99
}

esp_price = item.get('esp_price', 29.99)
atv_increase = esp_price + mock_attachment['price']

st.markdown(f"""
<div class="metric-box">
    <div style="font-size: 14px; color: #666; font-weight: bold;">ESTIMATED ATV INCREASE</div>
    <div class="metric-value">+${atv_increase:.2f}</div>
</div>
""", unsafe_allow_html=True)

st.markdown("### 🤖 Llama 3 Sales Coach")

def generate_pitch():
    system_prompt = """You are a Staples Sales Expert. Your goal is to increase ATV. When I provide product data, you must output:
1. The "Protection" Pitch: A 1-sentence hook to sell the Staples Protection Plan (ESP).
2. The "Bundle" Pitch: Suggest one high-margin NXT Technologies or TRU RED accessory that is CURRENTLY IN STOCK.
3. The "Urgency" Hook: Mention the specific unit count remaining (e.g., Only 3 left!) to close the sale.
Keep the total response under 60 words for easy reading on an iPhone screen."""

    prompt = f"""
    Product Data:
    Product: {{'name': '{item['name']}', 'price': {item['price']}}}
    ESP: {{'options': [{{'name': 'Staples Protection Plan', 'price': {esp_price}}}]}}
    Attachments: {{'attachments': [{{'name': '{mock_attachment['name']}', 'price': {mock_attachment['price']}}}]}}
    """
    
    client = ollama.Client(host='http://localhost:11434')
    try:
        response = client.chat(model='llama3', messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': prompt}
        ])
        return response['message']['content']
    except Exception as e:
        return f"⚠️ Error connecting to Ollama: {e}"

if st.button("Generate Pitch (Simulate Scan)", type="primary", use_container_width=True):
    with st.spinner("Connecting to Autonomous Brain (Llama 3)..."):
        pitch = generate_pitch()
        st.markdown(f'<div class="pitch-card">{pitch}</div>', unsafe_allow_html=True)
