import streamlit as st
import pandas as pd
import math

# =====================================
# 1. Page Configuration & Styling
# =====================================

st.set_page_config(
    page_title="Newsvendor Decision System",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 1rem;
    max-width: 1400px;
}
h1, h2, h3 {
    font-size: 17px !important;
    font-weight: 600 !important;
    margin-top: 0.8rem !important;
    margin-bottom: 0.5rem !important;
}
h4, h5, h6 {
    font-size: 15px !important;
    font-weight: 600 !important;
    margin-top: 0.5rem !important;
    margin-bottom: 0.3rem !important;
}
p, li, label {
    font-size: 14px !important;
    line-height: 1.4 !important;
}
div[data-testid="stVerticalBlock"] {
    gap: 0.6rem;
}
div[data-testid="stDataFrame"] {
    margin-top: 0.2rem;
}
hr {
    margin-top: 0.5rem;
    margin-bottom: 0.5rem;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# 2. Sidebar: Demo & Custom Mode
# =====================================

st.sidebar.header("系統操作模式")

demo_mode = st.sidebar.radio(
    "請選擇操作模式",
    ["Demo 模式", "自訂模式"],
    index=0,
    help="Demo 模式使用咖啡店甜點案例；自訂模式可自行設定商品參數。"
)

st.sidebar.divider()

st.sidebar.header("商品基本設定")

if demo_mode == "Demo 模式":
    st.sidebar.info(
        "展示案例：咖啡店每日限定甜點\n\n"
        "系統將使用預設商品成本、售價及需求分布。"
    )
    default_cost = 40.0
    default_price = 100.0
    default_N = 8
else:
    st.sidebar.info(
        "自訂案例：請依照實際商品條件輸入參數。"
    )
    default_cost = 2.0
    default_price = 10.0
    default_N = 8

c = st.sidebar.number_input(
    "單位進貨成本 (Cost)",
    min_value=1.0,
    max_value=100.0,
    value=default_cost,
    step=1.0,
    key=f"cost_{demo_mode}"
)

r = st.sidebar.number_input(
    "單位零售價格 (Retail Price)",
    min_value=1.0,
    max_value=100.0,
    value=default_price,
    step=1.0,
    key=f"price_{demo_mode}"
)

N = st.sidebar.number_input(
    "最大可能需求量 (N)",
    min_value=1,
    max_value=30,
    value=default_N,
    step=1,
    key=f"N_{demo_mode}"
)

N = int(N)

st.sidebar.divider()
st.sidebar.subheader("需求機率設定")
st.sidebar.caption("請輸入需求量為 0 到 N 時，各自發生的機率。")

default_probabilities = [
    0.06, 0.15, 0.22, 0.22, 0.17,
    0.10, 0.05, 0.02, 0.01
]

probabilities = []

for i in range(N + 1):
    if N == 8:
        default_value = default_probabilities[i]
    else:
        default_value = 1 / (N + 1)

    probability = st.sidebar.number_input(
        f"需求量 {i} 份的機率",
        min_value=0.0,
        max_value=1.0,
        value=float(default_value),
        step=0.01,
        format="%.4f",
        key=f"prob_{demo_mode}_{N}_{i}"
    )

    probabilities.append(probability)


# =====================================
# 1-2. Demo Scenario Header
# =====================================

if demo_mode == "Demo 模式":

    st.markdown(
        """
        <div style="margin-bottom: 8px;">
            <p style="font-size: 20px; font-weight: 600;">
                📊 智慧訂貨決策分析平台
            </p>
            <p style="font-size: 14px; color: #888888;">
                Newsvendor Decision Support System
            </p>
            <p style="font-size: 15px; font-weight: 600;">
                Demo Case｜咖啡店每日限定甜點訂貨決策
            </p>
            <p style="font-size: 14px; color: #888888;">
                模擬咖啡店每日甜點需求，協助管理者決定最佳訂貨量，
                降低缺貨與剩餘庫存風險。
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

else:

    st.markdown(
        """
        <div style="margin-bottom: 8px;">
            <p style="font-size: 20px; font-weight: 600;">
                📊 智慧訂貨決策分析平台
            </p>
            <p style="font-size: 14px; color: #888888;">
                Newsvendor Decision Support System
            </p>
            <p style="font-size: 14px;">
                自訂商品成本、售價與需求分布，
                分析最佳訂貨量、預期利潤及庫存風險。
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()


# =====================================
# 2. Core Calculation Functions
# =====================================

def calculate_profit(c, r, N, probabilities):
    """Calculate expected profit for every possible order quantity."""
    results = []

    for q in range(N + 1):
        expected_sales = sum(
            min(q, demand) * probabilities[demand]
            for demand in range(N + 1)
        )
        results.append(r * expected_sales - c * q)

    best_profit = max(results)
    best_q = next(
        q for q, profit in enumerate(results)
        if math.isclose(profit, best_profit, abs_tol=1e-9)
    )

    return best_q, best_profit, results


def adjust_demand_distribution(probabilities, factor):
    """Shift the demand distribution according to a scenario factor."""
    N = len(probabilities) - 1
    new_probabilities = [0.0] * (N + 1)

    for demand, probability in enumerate(probabilities):
        new_demand = min(demand * factor, N)
        lower = int(new_demand)
        upper = min(lower + 1, N)

        upper_weight = new_demand - lower
        lower_weight = 1 - upper_weight

        new_probabilities[lower] += probability * lower_weight
        new_probabilities[upper] += probability * upper_weight

    return new_probabilities


def classify_risk(probability):
    """Classify inventory risk using demonstration thresholds."""
    if probability > 0.30:
        return "高"
    elif probability >= 0.10:
        return "中"
    return "低"



# =====================================
# 4. Input Validation
# =====================================

probability_sum = sum(probabilities)

if c >= r:
    st.error("零售價格必須高於進貨成本，請重新設定。")
    st.stop()

if not math.isclose(probability_sum, 1.0, abs_tol=0.000001):
    st.warning(
        f"目前機率總和為 {probability_sum:.4f}，"
        "請調整至 1.0000 才能進行計算。"
    )
    st.stop()


# =====================================
# 5. Baseline Newsvendor Analysis
# =====================================

best_q, best_profit, results = calculate_profit(
    c, r, N, probabilities
)

expected_demand = sum(
    demand * probabilities[demand]
    for demand in range(N + 1)
)

expected_sales = sum(
    min(best_q, demand) * probabilities[demand]
    for demand in range(N + 1)
)

st.subheader("決策結果總覽")

col1, col2, col3, col4 = st.columns(4)

col1.metric("最佳訂貨量", f"{best_q} 份")
col2.metric("最高預期利潤", f"${best_profit:.2f}")
col3.metric("預期需求量", f"{expected_demand:.2f} 份")
col4.metric("預期銷售量", f"{expected_sales:.2f} 份")

st.divider()

st.subheader("不同訂貨量的預期利潤")

profit_df = pd.DataFrame({
    "訂貨量": list(range(N + 1)),
    "預期利潤": results
})

st.bar_chart(
    profit_df.set_index("訂貨量"),
    y="預期利潤"
)

st.caption(f"最高預期利潤對應的訂貨量為 {best_q} 份。")

st.subheader("訂貨量與利潤比較")

display_df = profit_df.copy()
display_df["預期利潤"] = display_df["預期利潤"].round(2)
display_df["決策標記"] = display_df["訂貨量"].apply(
    lambda q: "最佳方案" if q == best_q else ""
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# =====================================
# 6. Baseline Decision Analysis
# =====================================

st.divider()
st.subheader("原始情境決策分析")

underage_cost = r - c
overage_cost = c
critical_ratio = underage_cost / (underage_cost + overage_cost)

stockout_probability = sum(
    probabilities[demand]
    for demand in range(N + 1)
    if demand > best_q
)

leftover_probability = sum(
    probabilities[demand]
    for demand in range(N + 1)
    if demand < best_q
)

baseline_decision_df = pd.DataFrame({
    "評估指標": [
        "建議訂貨量",
        "最高預期利潤",
        "缺貨成本（每份）",
        "過量庫存成本（每份）",
        "臨界比率 (Critical Ratio)",
        "缺貨機率",
        "剩餘庫存機率"
    ],
    "分析結果": [
        f"{best_q} 份",
        f"${best_profit:.2f}",
        f"${underage_cost:.2f}",
        f"${overage_cost:.2f}",
        f"{critical_ratio:.2%}",
        f"{stockout_probability:.2%}",
        f"{leftover_probability:.2%}"
    ]
})

st.dataframe(
    baseline_decision_df,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "註：本系統以 Newsvendor 數學模型及預設規則產生建議，"
    "目前尚未串接生成式 AI。"
)


# =====================================
# 7. Scenario Analysis
# =====================================

st.divider()
st.header("Scenario Analysis")
st.write("模擬不同市場條件，觀察最佳訂貨量與預期利潤的變化。")

st.subheader("情境參數設定")

col1, col2, col3 = st.columns(3)

with col1:
    cost_change = st.slider(
        "進貨成本變化 (%)",
        min_value=-50,
        max_value=100,
        value=20,
        step=5
    )

with col2:
    price_change = st.slider(
        "零售價格變化 (%)",
        min_value=-50,
        max_value=100,
        value=-10,
        step=5
    )

with col3:
    demand_change = st.slider(
        "市場需求變化 (%)",
        min_value=-50,
        max_value=100,
        value=20,
        step=5
    )


# =====================================
# 8. Scenario Calculations
# =====================================

scenario_cost = c * (1 + cost_change / 100)
scenario_price = r * (1 + price_change / 100)

scenario_probabilities = adjust_demand_distribution(
    probabilities,
    1 + demand_change / 100
)

base_q, base_profit, base_results = calculate_profit(
    c, r, N, probabilities
)

scenario_q, scenario_profit, scenario_results = calculate_profit(
    scenario_cost,
    scenario_price,
    N,
    scenario_probabilities
)

base_demand = sum(
    demand * probability
    for demand, probability in enumerate(probabilities)
)

scenario_demand = sum(
    demand * probability
    for demand, probability in enumerate(scenario_probabilities)
)

demand_difference = scenario_demand - base_demand
order_difference = scenario_q - base_q
profit_difference = scenario_profit - base_profit

base_margin = r - c
scenario_margin = scenario_price - scenario_cost
margin_difference = scenario_margin - base_margin

scenario_stockout_probability = sum(
    scenario_probabilities[demand]
    for demand in range(N + 1)
    if demand > scenario_q
)

scenario_leftover_probability = sum(
    scenario_probabilities[demand]
    for demand in range(N + 1)
    if demand < scenario_q
)

expected_stockout = sum(
    max(demand - scenario_q, 0) * scenario_probabilities[demand]
    for demand in range(N + 1)
)

expected_leftover = sum(
    max(scenario_q - demand, 0) * scenario_probabilities[demand]
    for demand in range(N + 1)
)

profit_without_adjustment = scenario_results[base_q]
adjustment_benefit = scenario_profit - profit_without_adjustment


# =====================================
# 9. Baseline vs. Scenario Comparison
# =====================================

st.subheader("原始情境與調整後情境比較")

comparison_kpi_1, comparison_kpi_2 = st.columns(2)

with comparison_kpi_1:
    st.markdown("**原始情境**")
    st.metric("最佳訂貨量", f"{base_q} 份")
    st.metric("預期利潤", f"${base_profit:.2f}")

with comparison_kpi_2:
    st.markdown("**調整後情境**")
    st.metric(
        "最佳訂貨量",
        f"{scenario_q} 份",
        delta=f"{order_difference:+d} 份"
    )
    st.metric(
        "預期利潤",
        f"${scenario_profit:.2f}",
        delta=f"${profit_difference:+.2f}"
    )

st.subheader("不同訂貨量的預期利潤比較")

comparison_df = pd.DataFrame({
    "訂貨量": list(range(N + 1)),
    "原始情境": base_results,
    "調整後情境": scenario_results
})

st.line_chart(comparison_df.set_index("訂貨量"))

st.caption("比較市場條件改變前後，各訂貨量對應的預期利潤。")


# =====================================
# 10. Operational Scenario Analysis
# =====================================

st.markdown("**① 營運情境分析總表**")

# Demand status
if demand_difference > 0.01:
    demand_status = "需求增加"
    demand_action = "留意備貨不足，評估供貨能力"
elif demand_difference < -0.01:
    demand_status = "需求減少"
    demand_action = "避免過度備貨，控制庫存"
else:
    demand_status = "需求穩定"
    demand_action = "維持觀察"

# Margin status
if scenario_cost >= scenario_price:
    margin_status = "獲利條件不佳"
    margin_action = "優先重新議價或調整售價"
elif margin_difference < -0.01:
    margin_status = "單位毛利下降"
    margin_action = "控制採購成本或檢視定價"
elif margin_difference > 0.01:
    margin_status = "單位毛利增加"
    margin_action = "評估銷售規模與供貨能力"
else:
    margin_status = "單位毛利穩定"
    margin_action = "持續監控成本與售價"

# Order status
if scenario_cost >= scenario_price:
    order_status = "暫不建議擴大訂貨"
    order_action = "先改善成本與定價條件"
elif order_difference > 0:
    order_status = "建議增加訂貨"
    order_action = f"增加 {order_difference} 份"
elif order_difference < 0:
    order_status = "建議降低訂貨"
    order_action = f"減少 {abs(order_difference)} 份"
else:
    order_status = "維持原訂貨量"
    order_action = "目前不需調整訂貨量"

# Profit status
if profit_difference > 0.01:
    profit_status = "預期利潤增加"
    profit_action = "新情境獲利表現改善"
elif profit_difference < -0.01:
    profit_status = "預期利潤下降"
    profit_action = "重新檢視成本、售價與需求"
else:
    profit_status = "預期利潤持平"
    profit_action = "持續觀察營運表現"

operation_df = pd.DataFrame({
    "分析面向": [
        "市場需求",
        "成本與定價",
        "訂貨策略",
        "獲利能力"
    ],
    "原始情境": [
        f"{base_demand:.2f} 份",
        f"${base_margin:.2f}",
        f"{base_q} 份",
        f"${base_profit:.2f}"
    ],
    "調整後情境": [
        f"{scenario_demand:.2f} 份",
        f"${scenario_margin:.2f}",
        f"{scenario_q} 份",
        f"${scenario_profit:.2f}"
    ],
    "變化結果": [
        demand_status,
        margin_status,
        order_status,
        profit_status
    ],
    "建議行動": [
        demand_action,
        margin_action,
        order_action,
        profit_action
    ]
})

st.dataframe(
    operation_df,
    use_container_width=True,
    hide_index=True
)

st.markdown("**庫存風險補充指標**")

inventory_df = pd.DataFrame({
    "評估指標": [
        "預期缺貨量",
        "預期剩餘庫存量",
        "缺貨機率",
        "剩餘庫存機率"
    ],
    "調整後情境": [
        f"{expected_stockout:.2f} 份",
        f"{expected_leftover:.2f} 份",
        f"{scenario_stockout_probability:.2%}",
        f"{scenario_leftover_probability:.2%}"
    ]
})

st.dataframe(
    inventory_df,
    use_container_width=True,
    hide_index=True
)


# =====================================
# 11. Inventory Risk Assessment
# =====================================

st.markdown("**② 庫存風險綜合評估**")

high_risk_threshold = 0.30
medium_risk_threshold = 0.10

stockout_risk = classify_risk(scenario_stockout_probability)
leftover_risk = classify_risk(scenario_leftover_probability)

stockout_high = stockout_risk == "高"
leftover_high = leftover_risk == "高"

if stockout_high and leftover_high:
    risk_level = "高"
    risk_title = "需求不確定性偏高"
    risk_reason = (
        "缺貨與剩餘庫存機率皆偏高，"
        "代表需求分布較分散。"
    )
    risk_action = (
        "增加需求資料蒐集，並評估分批採購或彈性補貨。"
    )
elif stockout_high:
    risk_level = "高"
    risk_title = "缺貨風險偏高"
    risk_reason = (
        "需求超過訂貨量的機率較高，可能造成銷售機會損失。"
    )
    risk_action = "重新評估訂貨量與供應商供貨能力。"
elif leftover_high:
    risk_level = "高"
    risk_title = "剩餘庫存風險偏高"
    risk_reason = (
        "需求低於訂貨量的機率較高，可能造成庫存積壓。"
    )
    risk_action = "檢視採購規模，降低庫存與資金占用。"
elif stockout_risk == "中" or leftover_risk == "中":
    risk_level = "中"
    risk_title = "存在一定程度的庫存風險"
    risk_reason = "缺貨或剩餘庫存機率落在中等風險區間。"
    risk_action = (
        "持續追蹤實際銷售數據，並依需求變化調整訂貨策略。"
    )
else:
    risk_level = "低"
    risk_title = "目前庫存風險相對穩定"
    risk_reason = "缺貨與剩餘庫存機率皆低於中等風險門檻。"
    risk_action = "維持目前訂貨策略，持續監控市場需求。"

risk_df = pd.DataFrame({
    "風險指標": ["缺貨風險", "剩餘庫存風險"],
    "發生機率": [
        f"{scenario_stockout_probability:.2%}",
        f"{scenario_leftover_probability:.2%}"
    ],
    "風險等級": [stockout_risk, leftover_risk],
    "風險說明": ["需求高於訂貨量", "需求低於訂貨量"]
})

st.dataframe(
    risk_df,
    use_container_width=True,
    hide_index=True
)

st.markdown("**整體風險判斷**")

overall_risk_df = pd.DataFrame({
    "評估項目": [
        "整體風險等級",
        "主要風險",
        "判斷原因",
        "建議管理行動"
    ],
    "分析結果": [
        risk_level,
        risk_title,
        risk_reason,
        risk_action
    ]
})

st.dataframe(
    overall_risk_df,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "註：風險分級採用 10% 與 30% 作為示範門檻；"
    "低風險為低於 10%，中風險為 10% 至 30%（含），"
    "高風險為高於 30%。實際門檻應依產業特性與企業風險承受程度調整。"
)


# =====================================
# 12. Decision Priority Logic
# =====================================

if scenario_cost >= scenario_price:
    priority = "成本與定價管理"
    priority_reason = "調整後成本已高於或等於售價，單位商品缺乏獲利空間。"
    priority_action = "優先檢討進貨成本與商品定價。"

elif margin_difference <= -0.20 * (r - c):
    priority = "單位毛利管理"
    priority_reason = "調整後單位毛利大幅下降，獲利空間受到明顯壓縮。"
    priority_action = "優先檢討成本結構、採購條件與商品售價。"

elif stockout_high and leftover_high:
    priority = "需求與庫存管理"
    priority_reason = "缺貨與剩餘庫存風險同時偏高。"
    priority_action = "重新評估需求分布與訂貨策略。"

elif stockout_high:
    priority = "供貨與缺貨管理"
    priority_reason = "缺貨風險偏高，可能錯失銷售機會。"
    priority_action = "優先檢視需求變化並適度提高訂貨量。"

elif leftover_high:
    priority = "庫存與採購管理"
    priority_reason = "剩餘庫存風險偏高，可能增加庫存成本。"
    priority_action = "檢討採購數量，避免過量備貨。"

elif profit_difference < -0.01:
    priority = "獲利能力管理"
    priority_reason = "情境調整後整體預期利潤下降。"
    priority_action = "檢視訂貨策略與營運成本。"

elif margin_difference < -0.01:
    priority = "單位毛利管理"
    priority_reason = "單位毛利較原始情境下降。"
    priority_action = "檢討成本與定價策略。"

else:
    priority = "持續監控與營運管理"
    priority_reason = "目前未出現明顯的營運風險。"
    priority_action = "維持現行策略並持續追蹤營運數據。"

# =====================================
# 13. Smart Decision Summary
# =====================================

st.markdown("**③ 智慧決策摘要**")

# -------------------------------------
# 1. Demand Situation Diagnosis
# -------------------------------------

if demand_difference >= 0.20:
    demand_message = "需求大幅上升"
    demand_analysis = "預期需求明顯增加，應重新評估備貨能力。"
elif demand_difference >= 0.05:
    demand_message = "需求明顯上升"
    demand_analysis = "預期需求增加，可評估適度提高訂貨量。"
elif demand_difference <= -0.20:
    demand_message = "需求大幅下降"
    demand_analysis = "預期需求明顯減少，需留意庫存積壓風險。"
elif demand_difference <= -0.05:
    demand_message = "需求明顯下降"
    demand_analysis = "預期需求減少，建議審慎調整訂貨量。"
else:
    demand_message = "需求大致穩定"
    demand_analysis = "需求變化幅度有限，可持續觀察市場狀況。"


# -------------------------------------
# 2. Cost and Margin Diagnosis
# -------------------------------------

if scenario_cost >= scenario_price:
    margin_message = "單位毛利為零或負數"
    margin_analysis = "目前商品缺乏正向單位毛利，應優先檢視成本與售價。"
elif margin_difference <= -0.20 * (r - c):
    margin_message = "單位毛利明顯下降"
    margin_analysis = "成本或售價變化壓縮獲利空間，應重新評估成本結構。"
elif margin_difference < -0.01:
    margin_message = "單位毛利下降"
    margin_analysis = "單位獲利能力減弱，建議持續追蹤成本與定價。"
elif margin_difference > 0.01:
    margin_message = "單位毛利增加"
    margin_analysis = "單位獲利空間改善，可進一步評估訂貨策略。"
else:
    margin_message = "單位毛利維持穩定"
    margin_analysis = "單位獲利條件沒有明顯變化。"


# -------------------------------------
# 3. Profit Diagnosis
# -------------------------------------

if profit_difference > 0.01:
    profit_message = f"預期利潤增加 ${profit_difference:.2f}"
    profit_analysis = "調整後的整體預期獲利有所改善。"
elif profit_difference < -0.01:
    profit_message = f"預期利潤減少 ${abs(profit_difference):.2f}"
    profit_analysis = "調整後的整體預期獲利下降，應檢視影響因素。"
else:
    profit_message = "預期利潤維持不變"
    profit_analysis = "調整前後的預期利潤差異不大。"


# -------------------------------------
# 4. Inventory Risk Diagnosis
# -------------------------------------

risk_message = risk_title

if stockout_high and leftover_high:
    risk_analysis = "缺貨與剩餘庫存風險皆高，需求不確定性值得特別關注。"
elif stockout_high:
    risk_analysis = "缺貨風險偏高，應留意訂貨量是否足以滿足需求。"
elif leftover_high:
    risk_analysis = "剩餘庫存風險偏高，應避免訂貨過量。"
else:
    risk_analysis = "目前庫存風險相對可控，但仍需持續監控需求。"


# -------------------------------------
# 5. Summary Table
# -------------------------------------

decision_df = pd.DataFrame({
    "決策面向": [
        "市場需求",
        "成本與毛利",
        "庫存風險",
        "獲利能力"
    ],
    "數據診斷": [
        demand_message,
        margin_message,
        risk_message,
        profit_message
    ],
    "分析說明": [
        demand_analysis,
        margin_analysis,
        risk_analysis,
        profit_analysis
    ]
})

st.dataframe(
    decision_df,
    use_container_width=True,
    hide_index=True
)


# -------------------------------------
# 6. Management Recommendation
# -------------------------------------

if scenario_cost >= scenario_price:
    final_recommendation = (
        "優先改善商品成本與定價條件。"
        "在恢復正向單位毛利前，不宜單純透過增加訂貨量追求營收。"
    )

elif stockout_high and leftover_high:
    final_recommendation = (
        "目前缺貨與剩餘庫存風險皆高，"
        "建議蒐集更完整的需求資料，並評估分批採購與彈性補貨。"
    )

elif stockout_high:
    final_recommendation = (
        f"目前缺貨風險偏高，可評估將訂貨量調整至 "
        f"{scenario_q} 份，並確認供應商是否具備穩定供貨能力。"
    )

elif leftover_high:
    final_recommendation = (
        f"目前剩餘庫存風險偏高，建議審慎控制訂貨量，"
        f"並以 {scenario_q} 份作為目前的參考訂貨策略。"
    )

elif demand_difference >= 0.05 and profit_difference > 0.01:
    final_recommendation = (
        "需求與預期利潤皆呈現正向變化，"
        "可採用目前的最佳訂貨量，並持續追蹤需求變化。"
    )

elif demand_difference <= -0.05:
    final_recommendation = (
        "市場需求呈現下降，建議採取較審慎的備貨策略，"
        "並持續觀察需求是否進一步下滑。"
    )

else:
    final_recommendation = (
        f"目前營運條件相對穩定，建議採用 {scenario_q} 份的訂貨策略，"
        "並持續監控市場需求與庫存風險。"
    )


st.markdown("**最終管理建議**")

st.info(final_recommendation)

st.caption(
    "註：本摘要由數學模型與預設決策規則自動生成，"
    "需求變化分類門檻為系統示範設定，並非產業通用標準。"
)


# =====================================
# 14. Profit-Risk Trade-off
# =====================================

st.markdown("**④ 獲利與風險權衡分析 (Profit-Risk Trade-off)**")

conservative_q = max(0, scenario_q - 1)
optimal_q = scenario_q
aggressive_q = min(N, scenario_q + 1)

strategies = {
    "保守策略": conservative_q,
    "最佳策略": optimal_q,
    "積極策略": aggressive_q
}

tradeoff_results = []

for strategy_name, order_qty in strategies.items():
    expected_sales_for_strategy = sum(
        min(order_qty, demand) * scenario_probabilities[demand]
        for demand in range(N + 1)
    )

    expected_profit_for_strategy = (
        scenario_price * expected_sales_for_strategy
        - scenario_cost * order_qty
    )

    stockout_prob = sum(
        scenario_probabilities[demand]
        for demand in range(N + 1)
        if demand > order_qty
    )

    leftover_prob = sum(
        scenario_probabilities[demand]
        for demand in range(N + 1)
        if demand < order_qty
    )

    expected_stockout_qty = sum(
        max(demand - order_qty, 0) * scenario_probabilities[demand]
        for demand in range(N + 1)
    )

    expected_leftover_qty = sum(
        max(order_qty - demand, 0) * scenario_probabilities[demand]
        for demand in range(N + 1)
    )

    tradeoff_results.append({
        "訂貨策略": strategy_name,
        "訂貨量": order_qty,
        "預期利潤": round(expected_profit_for_strategy, 2),
        "缺貨機率": f"{stockout_prob:.2%}",
        "剩餘庫存機率": f"{leftover_prob:.2%}",
        "預期缺貨量": round(expected_stockout_qty, 2),
        "預期剩餘庫存量": round(expected_leftover_qty, 2)
    })

tradeoff_df = pd.DataFrame(tradeoff_results)

st.markdown("**策略比較表**")
st.dataframe(
    tradeoff_df,
    use_container_width=True,
    hide_index=True
)

st.markdown("**不同策略的預期利潤比較**")

profit_chart_df = pd.DataFrame({
    "訂貨策略": [item["訂貨策略"] for item in tradeoff_results],
    "預期利潤": [item["預期利潤"] for item in tradeoff_results]
})

st.bar_chart(
    profit_chart_df,
    x="訂貨策略",
    y="預期利潤"
)

st.caption(
    "保守策略著重降低庫存投入；積極策略著重降低缺貨風險。"
    "若最佳訂貨量已達 0 或最大需求量，部分策略的訂貨量可能相同。"
)


# =====================================
# 15. Decision Priority Display
# =====================================

st.markdown("**⑤ 決策優先順序 (Decision Priority)**")

priority_summary_df = pd.DataFrame({
    "決策項目": [
        "優先管理事項",
        "判斷原因",
        "建議行動"
    ],
    "分析結果": [
        priority,
        priority_reason,
        priority_action
    ]
})

st.dataframe(
    priority_summary_df,
    use_container_width=True,
    hide_index=True
)

priority_df = pd.DataFrame({
    "評估指標": [
        "單位毛利變化",
        "預期利潤變化",
        "缺貨機率",
        "剩餘庫存機率"
    ],
    "目前結果": [
        f"${margin_difference:+.2f}",
        f"${profit_difference:+.2f}",
        f"{scenario_stockout_probability:.2%}",
        f"{scenario_leftover_probability:.2%}"
    ]
})

st.markdown("**決策依據**")
st.dataframe(
    priority_df,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "註：決策優先順序依照預先設定的規則判斷；"
    "若同時存在多項風險，會優先處理條件排序較前面的問題。"
)


# =====================================
# 16. Scenario Summary
# =====================================

st.markdown("**⑥ 情境參數摘要 (Scenario Summary)**")

summary_df = pd.DataFrame({
    "項目": [
        "進貨成本",
        "零售價格",
        "預期需求量",
        "最佳訂貨量",
        "最高預期利潤"
    ],
    "原始情境": [
        f"${c:.2f}",
        f"${r:.2f}",
        f"{base_demand:.2f} 份",
        f"{base_q} 份",
        f"${base_profit:.2f}"
    ],
    "調整後情境": [
        f"${scenario_cost:.2f}",
        f"${scenario_price:.2f}",
        f"{scenario_demand:.2f} 份",
        f"{scenario_q} 份",
        f"${scenario_profit:.2f}"
    ]
})

st.dataframe(
    summary_df,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "註：需求情境係依照使用者設定的需求變化率調整原始機率分布，"
    "屬於情境模擬假設，並非實際市場需求預測。"
)


# =====================================
# 17. Footer
# =====================================

st.divider()
st.caption("Newsvendor Decision Support System | Portfolio MVP")
