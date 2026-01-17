import streamlit as st
import math

# 1. 页面基本配置
st.set_page_config(page_title="矿热炉参数一体化自由推演", layout="wide")

# 2. 纯净商务风格 CSS (移除图标)
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricContainer"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 10px;
        border-radius: 4px;
    }
    .stNumberInput label { font-size: 0.85em; font-weight: 600; color: #475569; }
    h2, h5 { color: #1e293b; border-left: 4px solid #3b82f6; padding-left: 10px; }
    </style>
    """, unsafe_allow_html=True)

st.markdown("<h2 style='text-align: center; border:none;'>矿热炉参数全自由推演一体化系统</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #64748b;'>填入任意数值，系统自动补全剩余空白并同步硬件逻辑</p>", unsafe_allow_html=True)
st.divider()

# 3. 初始化会话状态 (设定一组协议标准初始值)
if 's_rated' not in st.session_state:
    st.session_state.s_rated = 45000.0   # 额定容量
    st.session_state.overload = 20.0    # 超负荷
    st.session_state.p_active = 48000.0  # 有功功率
    st.session_state.u_sys_common = 310.0 # 常用电压
    st.session_state.u_sys_max = 330.0    # 最高电压
    st.session_state.cos_phi1 = 0.55     # 自然因数
    st.session_state.cos_phi2 = 0.85     # 目标因数
    st.session_state.q_eff = 43139.0     # 有效总容量
    st.session_state.q_inst = 70106.0    # 安装总容量
    st.session_state.u_cap_n = 400.0     # 匹配电压
    st.session_state.q_unit = 90.0       # 单台容量
    st.session_state.total_steps = 44    # 投切路数

# 4. 核心全向联动逻辑 (无标签纯净版)
def global_sync(trigger_key):
    # 变压器、出力与负荷平衡逻辑
    if trigger_key in ["s_rated", "overload", "cos_phi2"]:
        st.session_state.p_active = st.session_state.s_rated * (1 + st.session_state.overload/100) * st.session_state.cos_phi2
    elif trigger_key == "p_active":
        st.session_state.overload = (st.session_state.p_active / (st.session_state.s_rated * st.session_state.cos_phi2) - 1) * 100

    # 容量演算逻辑
    tan_diff = math.tan(math.acos(st.session_state.cos_phi1)) - math.tan(math.acos(st.session_state.cos_phi2))
    st.session_state.q_eff = st.session_state.p_active * tan_diff
    
    # 根据电压自动匹配规格逻辑
    if st.session_state.u_sys_max <= 315:
        st.session_state.u_cap_n, st.session_state.q_unit = 380.0, 84.0
    elif st.session_state.u_sys_max <= 345:
        st.session_state.u_cap_n, st.session_state.q_unit = 400.0, 90.0

    # 安装容量推演逻辑
    st.session_state.q_inst = st.session_state.q_eff * (1 - 0.01) * (st.session_state.u_cap_n**2 / st.session_state.u_sys_common**2)
    
    # 物理配置反推逻辑
    q_step_val = st.session_state.q_unit * 6
    st.session_state.total_steps = math.ceil((st.session_state.q_inst / 3) / q_step_val)

# 5. 一体化扁平布局 (全部放在第一屏)
with st.container():
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("##### 变压器与负荷")
        st.number_input("额定容量 (kVA)", key="s_rated", on_change=global_sync, args=("s_rated",))
        st.number_input("长期超负荷 (%)", key="overload", on_change=global_sync, args=("overload",))
        st.number_input("有功功率 (kW)", key="p_active", on_change=global_sync, args=("p_active",))
        
    with col2:
        st.markdown("##### 电压与因数")
        st.number_input("常用电压 (V)", key="u_sys_common", on_change=global_sync, args=("u_sys_common",))
        st.number_input("最高电压 (V)", key="u_sys_max", on_change=global_sync, args=("u_sys_max",))
        st.slider("自然因数 cosφ1", 0.40, 0.90, key="cos_phi1", on_change=global_sync, args=("cos_phi1",))
        st.slider("目标因数 cosφ2", 0.80, 0.98, key="cos_phi2", on_change=global_sync, args=("cos_phi2",))

    with col3:
        st.markdown("##### 容量推演结论")
        st.number_input("有效总容量 (kVar)", key="q_eff", on_change=global_sync, args=("q_eff",))
        st.number_input("安装总容量 (kVar)", key="q_inst", on_change=global_sync, args=("q_inst",))
        p_ratio = (st.session_state.p_active / st.session_state.s_rated) * 100
        st.metric("变压器利用率", f"{p_ratio:.1f}%")

    with col4:
        st.markdown("##### 硬件选型指标")
        st.number_input("电容器电压 (V)", key="u_cap_n", on_change=global_sync, args=("u_cap_n",))
        st.number_input("单台容量 (kVar)", key="q_unit", on_change=global_sync, args=("q_unit",))
        st.number_input("投切路数 (每相)", key="total_steps", on_change=global_sync, args=("total_steps",))

st.divider()

# 6. 底部实时核算展示 (移除所有表情)
q_step_final = st.session_state.q_unit * 6
actual_total_q = q_step_final * st.session_state.total_steps * 3
i_run = q_step_final / (math.sqrt(3) * st.session_state.u_sys_common / 1000)
load_pct = (i_run / 1800.0) * 100

st.markdown("##### 物理配置与安全实时核算")
res_c1, res_c2, res_c3, res_c4 = st.columns(4)

res_c1.metric("实配安装总量", f"{actual_total_q:.0f} kVar")
res_c2.metric("建议柜数 (每相)", f"{math.ceil(st.session_state.total_steps / 6)} 台")
res_c3.metric("支路运行电流", f"{i_run:.2f} A")
res_c4.metric("接触器负载率", f"{load_pct:.1f}%")

st.caption("注：演算系统逻辑已对齐锦州世纪通力技术标准，支持全参数自由互推。")
