import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.title("Total Cost of Ownership (TCO) Calculator for Artificial Lift Systems")

# --------------------------
# Input Section: One by One with Explanations
# --------------------------
st.header("Input Parameters")

# Vendor A Information
st.subheader("Vendor A Information")
vendor_a_name = st.text_input("Enter Vendor A Name:", placeholder="Vendor A")
st.write("Provide a descriptive name for Vendor A.")
vendor_a_mtbf_str = st.text_input("Enter Vendor A MTBF (in days):", placeholder="1350")
st.write("MTBF (Mean Time Between Failures) represents the expected duration (in days) between equipment failures for Vendor A.")
vendor_a_esp_cost_str = st.text_input("Enter Vendor A ESP Cost ($):", placeholder="300,000")
st.write("Enter the ESP (Electric Submersible Pump) cost for Vendor A. Use commas for clarity if needed.")

# Vendor B Information
st.subheader("Vendor B Information")
vendor_b_name = st.text_input("Enter Vendor B Name:", placeholder="Vendor B")
st.write("Provide a descriptive name for Vendor B.")
vendor_b_mtbf_str = st.text_input("Enter Vendor B MTBF (in days):", placeholder="1080")
st.write("MTBF for Vendor B's equipment (in days).")
vendor_b_esp_cost_str = st.text_input("Enter Vendor B ESP Cost ($):", placeholder="250,000")
st.write("Enter the ESP cost for Vendor B. Use commas for clarity if needed.")

# Common Inputs
st.subheader("Common Inputs")
wells_str = st.text_input("Enter Number of Wells:", placeholder="60")
st.write("Total number of wells considered in the analysis.")
wo_cost_str = st.text_input("Enter Workover Cost ($):", placeholder="150,000")
st.write("The cost associated with each workover operation.")
bopd_avg_str = st.text_input("Enter Average BOPD (Barrels per Day):", placeholder="300")
st.write("Average barrels of oil produced per day (BOPD) per well.")
npt_days_str = st.text_input("Enter NPT Days per Workover:", placeholder="7")
st.write("The average number of non-productive (NPT) days per workover.")
oil_price_str = st.text_input("Enter Oil Price ($/Barrel):", placeholder="80")
st.write("Current market price of oil per barrel.")

# --------------------------
# Helper Function to Parse Numbers
# --------------------------
def parse_number(num_str):
    try:
        return float(num_str.replace(",", ""))
    except:
        return None

# --------------------------
# Calculation & Display on Button Click
# --------------------------
if st.button("Calculate TCO"):
    # Convert numeric inputs; ensure none are missing and vendor names are provided.
    vendor_a_mtbf = parse_number(vendor_a_mtbf_str)
    vendor_a_esp_cost = parse_number(vendor_a_esp_cost_str)
    vendor_b_mtbf = parse_number(vendor_b_mtbf_str)
    vendor_b_esp_cost = parse_number(vendor_b_esp_cost_str)
    wells_n = parse_number(wells_str)
    wo_cost = parse_number(wo_cost_str)
    bopd_avg = parse_number(bopd_avg_str)
    npt_days = parse_number(npt_days_str)
    oil_price = parse_number(oil_price_str)

    if (None in [vendor_a_mtbf, vendor_a_esp_cost, vendor_b_mtbf, vendor_b_esp_cost, 
                 wells_n, wo_cost, bopd_avg, npt_days, oil_price] or 
        vendor_a_name.strip() == "" or vendor_b_name.strip() == ""):
        st.error("Please fill in all input fields with valid numbers and vendor names.")
        st.stop()

    # Calculate workovers per year for each vendor.
    def calc_workovers(mtbf, wells):
        return (365 * wells) / mtbf

    wo_n_a = calc_workovers(vendor_a_mtbf, wells_n)
    wo_n_b = calc_workovers(vendor_b_mtbf, wells_n)

    # Annual cost components for each vendor
    annual_esp_a = wo_n_a * vendor_a_esp_cost
    annual_workover_a = wo_n_a * wo_cost
    annual_prod_loss_a = wo_n_a * (bopd_avg * npt_days * oil_price)

    annual_esp_b = wo_n_b * vendor_b_esp_cost
    annual_workover_b = wo_n_b * wo_cost
    annual_prod_loss_b = wo_n_b * (bopd_avg * npt_days * oil_price)

    # Annual TCO for each vendor
    tco_a = annual_esp_a + annual_workover_a + annual_prod_loss_a
    tco_b = annual_esp_b + annual_workover_b + annual_prod_loss_b

    # Savings computations
    raw_tco_savings = tco_b - tco_a
    # ESP cost difference (if positive, Vendor A’s annual ESP cost is higher)
    esp_cd = annual_esp_a - annual_esp_b
    # Adjusted savings: remove the ESP cost benefit (i.e. only workover and production loss impact)
    adjusted_tco_savings = raw_tco_savings + esp_cd
    savings_workover = annual_workover_b - annual_workover_a
    savings_production = annual_prod_loss_b - annual_prod_loss_a

    # --------------------------
    # Display Results
    # --------------------------
    st.header("Results")
    col1, col2 = st.columns(2)
    col1.metric(f"{vendor_a_name} Annual TCO", f"${tco_a:,.2f}")
    col2.metric(f"{vendor_b_name} Annual TCO", f"${tco_b:,.2f}")

    st.subheader("TCO Savings Analysis")
    st.write(f"**Raw TCO Savings ({vendor_b_name} - {vendor_a_name}):** ${raw_tco_savings:,.2f}")
    st.write(f"**Annual ESP Cost Difference ({vendor_a_name} - {vendor_b_name}):** ${esp_cd:,.2f}")
    st.write(f"**Adjusted Savings (Excluding ESP Cost Benefit):** ${adjusted_tco_savings:,.2f}")

    # --------------------------
    # Professional Cost Breakdown Comparison Table
    # --------------------------
    st.subheader("Cost Breakdown Comparison")
    html_table = f"""
    <style>
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th, td {{
            padding: 10px;
            border: 1px solid #ddd;
            text-align: right;
        }}
        th {{
            background-color: #f2f2f2;
        }}
        td:first-child, th:first-child {{
            text-align: left;
        }}
    </style>
    <table>
        <tr>
            <th>Cost Component</th>
            <th>{vendor_a_name}</th>
            <th>{vendor_b_name}</th>
        </tr>
        <tr>
            <td>ESP Cost</td>
            <td>${annual_esp_a:,.2f}</td>
            <td>${annual_esp_b:,.2f}</td>
        </tr>
        <tr>
            <td>Workover Cost</td>
            <td>${annual_workover_a:,.2f}</td>
            <td>${annual_workover_b:,.2f}</td>
        </tr>
        <tr>
            <td>Production Loss</td>
            <td>${annual_prod_loss_a:,.2f}</td>
            <td>${annual_prod_loss_b:,.2f}</td>
        </tr>
        <tr>
            <th>Total TCO</th>
            <th>${tco_a:,.2f}</th>
            <th>${tco_b:,.2f}</th>
        </tr>
    </table>
    """
    st.markdown(html_table, unsafe_allow_html=True)

    # --------------------------
    # Additional Visualizations
    # --------------------------
    st.header("Additional Visualizations")

    # 1. Annual Cost Breakdown: Stacked Bar Chart
    st.subheader("Annual Cost Breakdown")
    fig, ax = plt.subplots(figsize=(8, 6))
    vendors = [vendor_a_name, vendor_b_name]
    esp = [annual_esp_a, annual_esp_b]
    workover = [annual_workover_a, annual_workover_b]
    prod_loss = [annual_prod_loss_a, annual_prod_loss_b]
    ax.bar(vendors, esp, label="ESP Cost", color="steelblue")
    ax.bar(vendors, workover, bottom=esp, label="Workover Cost", color="orange")
    bottom_values = [esp[i] + workover[i] for i in range(len(vendors))]
    ax.bar(vendors, prod_loss, bottom=bottom_values, label="Production Loss", color="green")
    ax.set_ylabel("Annual Cost ($)")
    ax.set_title("Annual Cost Breakdown by Vendor")
    ax.legend()
    st.pyplot(fig)

    # 2. Pie Charts: Cost Composition for Each Vendor
    st.subheader("Cost Composition")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    ax1.pie([annual_esp_a, annual_workover_a, annual_prod_loss_a],
            labels=["ESP Cost", "Workover Cost", "Production Loss"],
            autopct="%1.1f%%", colors=["steelblue", "orange", "green"])
    ax1.set_title(f"{vendor_a_name} Composition")
    ax2.pie([annual_esp_b, annual_workover_b, annual_prod_loss_b],
            labels=["ESP Cost", "Workover Cost", "Production Loss"],
            autopct="%1.1f%%", colors=["steelblue", "orange", "green"])
    ax2.set_title(f"{vendor_b_name} Composition")
    st.pyplot(fig)

    # --------------------------
    # Final Conclusion (Including Key Numbers)
    # --------------------------
    st.header("Conclusion")
    if annual_esp_a > annual_esp_b:
        conclusion = (f"{vendor_b_name} offers a lower unit ESP cost with an annual ESP cost of ${annual_esp_b:,.2f} "
                      f"compared to {vendor_a_name}'s ${annual_esp_a:,.2f}. However, when factoring in more frequent workovers "
                      f"and production loss, the adjusted savings (excluding the ESP cost benefit) is only ${adjusted_tco_savings:,.2f}. "
                      "This indicates that a lower quoted ESP cost does not necessarily lead to a lower overall TCO.")
    else:
        conclusion = (f"{vendor_a_name} offers a lower unit ESP cost with an annual ESP cost of ${annual_esp_a:,.2f} "
                      f"compared to {vendor_b_name}'s ${annual_esp_b:,.2f}. However, after accounting for workover and production loss impacts, "
                      f"the adjusted savings (excluding the ESP cost benefit) is ${adjusted_tco_savings:,.2f}. "
                      "Thus, a lower unit ESP price might be misleading if equipment replacement is more frequent.")
    st.write(conclusion)
