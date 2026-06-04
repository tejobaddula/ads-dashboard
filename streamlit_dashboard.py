import streamlit as st
import pandas as pd
import altair as alt

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Cross-Channel Ads Dashboard", layout="wide")

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.kpi-card {
    background: linear-gradient(135deg, #1e293b, #0f172a);
    border: 1px solid #334155; border-radius: 12px;
    padding: 18px 20px; margin-bottom: 4px;
}
.kpi-label { font-size: 11px; font-weight: 600; text-transform: uppercase;
             letter-spacing: 1px; color: #64748b; margin-bottom: 6px; }
.kpi-value { font-size: 26px; font-weight: 700; color: #f1f5f9; letter-spacing: -1px; }
.kpi-sub   { font-size: 11px; color: #475569; margin-top: 4px; }
.section-title {
    font-size: 11px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 1.5px; color: #475569;
    border-left: 3px solid #3b82f6; padding-left: 10px;
    margin: 24px 0 12px;
}
.insight-box {
    background: #0f172a; border: 1px solid #1e293b;
    border-radius: 10px; padding: 16px 20px;
}
.insight-box h4 { color: #60a5fa; font-size: 13px; margin: 0 0 10px; }
.insight-box li { color: #94a3b8; font-size: 12px; line-height: 2; }
</style>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("ads_marketing_analytics.csv")
    df.columns = df.columns.str.lower()
    df['date'] = pd.to_datetime(df['date'])
    return df

df = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🎛 Filters")
    platforms = st.multiselect(
        "Platform", ["Facebook", "Google", "TikTok"],
        default=["Facebook", "Google", "TikTok"]
    )
    dates = st.date_input(
        "Date range",
        value=(df['date'].min(), df['date'].max()),
        min_value=df['date'].min(),
        max_value=df['date'].max()
    )
    st.markdown("---")
    st.markdown("<div style='color:#475569;font-size:11px'>Source: ads_marketing_analytics.csv<br>Jan 2024 · 3 platforms · 330 rows</div>", unsafe_allow_html=True)

# Apply filters
mask = df['platform'].isin(platforms)
if len(dates) == 2:
    mask &= (df['date'] >= pd.to_datetime(dates[0])) & (df['date'] <= pd.to_datetime(dates[1]))
fdf = df[mask].copy()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="background:linear-gradient(135deg,#1e3a5f,#0f172a);border-radius:14px;
     padding:22px 28px;margin-bottom:20px;border:1px solid #1e3a5f;">
  <div style="font-size:22px;font-weight:700;color:#f1f5f9;">📊 Cross-Channel Ads Dashboard</div>
  <div style="font-size:12px;color:#64748b;margin-top:4px;">
    Facebook · Google · TikTok &nbsp;|&nbsp; January 2024 &nbsp;|&nbsp; Unified performance view
  </div>
</div>""", unsafe_allow_html=True)

# ── KPI helpers ───────────────────────────────────────────────────────────────
def fmt(n):
    if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
    if n >= 1_000:     return f"{n/1_000:.1f}K"
    return str(int(n))

total_spend = fdf['spend'].sum()
total_imp   = fdf['impressions'].sum()
total_click = fdf['clicks'].sum()
total_conv  = fdf['conversions'].sum()
total_vv    = fdf['video_views'].sum()
blended_cpa = total_spend / total_conv  if total_conv  else 0
blended_ctr = total_click / total_imp   if total_imp   else 0
blended_cpc = total_spend / total_click if total_click else 0

# ── KPI Cards ─────────────────────────────────────────────────────────────────
cols = st.columns(6)
kpis = [
    ("💰 Total Spend",  f"${total_spend/1000:.1f}K",  "USD all platforms"),
    ("👁 Impressions",  fmt(total_imp),                "Total ad views"),
    ("🖱 Clicks",       fmt(total_click),              f"CTR {blended_ctr*100:.2f}%"),
    ("🎯 Conversions",  fmt(total_conv),               f"CPA ${blended_cpa:.2f}"),
    ("📹 Video Views",  fmt(total_vv),                 "FB + TikTok"),
    ("💲 Avg CPC",      f"${blended_cpc:.2f}",         "Cost per click"),
]
for col, (label, value, sub) in zip(cols, kpis):
    with col:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

COLORS = {"Facebook": "#1877f2", "Google": "#ea4335", "TikTok": "#69C9D0"}
color_scale = alt.Scale(domain=list(COLORS.keys()), range=list(COLORS.values()))

# ── Row 1: Daily Spend + Spend Share ─────────────────────────────────────────
st.markdown('<div class="section-title">Spend & Budget Allocation</div>', unsafe_allow_html=True)
c1, c2 = st.columns([3, 2])

with c1:
    daily = fdf.groupby(['date', 'platform']).agg(spend=('spend', 'sum')).reset_index()
    chart = alt.Chart(daily).mark_line(point=True, strokeWidth=2.5).encode(
        x=alt.X('date:T', title='Date', axis=alt.Axis(format='%b %d', labelAngle=-30)),
        y=alt.Y('spend:Q', title='Daily Spend ($)'),
        color=alt.Color('platform:N', scale=color_scale, legend=alt.Legend(title='Platform')),
        tooltip=['date:T', 'platform:N', alt.Tooltip('spend:Q', format='$.2f')]
    ).properties(title='Daily Spend by Platform', height=280).interactive()
    st.altair_chart(chart, use_container_width=True)

with c2:
    plat_spend = fdf.groupby('platform')['spend'].sum().reset_index()
    plat_spend['pct'] = (plat_spend['spend'] / plat_spend['spend'].sum() * 100).round(1)
    pie = alt.Chart(plat_spend).mark_arc(innerRadius=60, outerRadius=110).encode(
        theta=alt.Theta('spend:Q'),
        color=alt.Color('platform:N', scale=color_scale),
        tooltip=['platform:N', alt.Tooltip('spend:Q', format='$.0f'),
                 alt.Tooltip('pct:Q', format='.1f', title='%')]
    ).properties(title='Spend Share by Platform', height=280)
    st.altair_chart(pie, use_container_width=True)

# ── Row 2: CTR / CPC / CPA ───────────────────────────────────────────────────
st.markdown('<div class="section-title">Efficiency Metrics by Platform</div>', unsafe_allow_html=True)
pm = fdf.groupby('platform').agg(
    impressions=('impressions', 'sum'), clicks=('clicks', 'sum'),
    spend=('spend', 'sum'), conversions=('conversions', 'sum')
).reset_index()
pm['CTR (%)'] = (pm['clicks'] / pm['impressions'] * 100).round(2)
pm['CPC ($)'] = (pm['spend'] / pm['clicks']).round(2)
pm['CPA ($)'] = (pm['spend'] / pm['conversions']).round(2)

c1, c2, c3 = st.columns(3)
for col, metric, title in [
    (c1, 'CTR (%)', 'CTR % by Platform'),
    (c2, 'CPC ($)', 'CPC by Platform'),
    (c3, 'CPA ($)', 'CPA by Platform')
]:
    with col:
        bars = alt.Chart(pm).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
            x=alt.X('platform:N', title=None),
            y=alt.Y(f'{metric}:Q', title=metric),
            color=alt.Color('platform:N', scale=color_scale, legend=None),
            tooltip=['platform:N', alt.Tooltip(f'{metric}:Q', format='.2f')]
        ).properties(title=title, height=220)
        labels = alt.Chart(pm).mark_text(dy=-8, color='#94a3b8', fontSize=11).encode(
            x='platform:N', y=f'{metric}:Q',
            text=alt.Text(f'{metric}:Q', format='.2f')
        )
        st.altair_chart(bars + labels, use_container_width=True)

# ── Row 3: Conversions over time + Campaign breakdown ─────────────────────────
st.markdown('<div class="section-title">Conversions & Campaign Performance</div>', unsafe_allow_html=True)
c1, c2 = st.columns([3, 2])

with c1:
    daily_conv = fdf.groupby(['date', 'platform']).agg(conversions=('conversions', 'sum')).reset_index()
    chart = alt.Chart(daily_conv).mark_area(opacity=0.6, strokeWidth=2).encode(
        x=alt.X('date:T', title='Date', axis=alt.Axis(format='%b %d', labelAngle=-30)),
        y=alt.Y('conversions:Q', title='Conversions', stack=True),
        color=alt.Color('platform:N', scale=color_scale),
        tooltip=['date:T', 'platform:N', 'conversions:Q']
    ).properties(title='Daily Conversions by Platform', height=280).interactive()
    st.altair_chart(chart, use_container_width=True)

with c2:
    camp = fdf.groupby(['platform', 'campaign_name']).agg(
        spend=('spend', 'sum'), conversions=('conversions', 'sum')
    ).reset_index()
    camp['cpa'] = (camp['spend'] / camp['conversions']).round(2)
    camp = camp.sort_values('spend', ascending=False).head(8)
    chart = alt.Chart(camp).mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6).encode(
        x=alt.X('spend:Q', title='Spend ($)'),
        y=alt.Y('campaign_name:N', sort='-x', title=None),
        color=alt.Color('platform:N', scale=color_scale),
        tooltip=['platform:N', 'campaign_name:N',
                 alt.Tooltip('spend:Q', format='$.0f'),
                 alt.Tooltip('cpa:Q', format='$.2f', title='CPA')]
    ).properties(title='Top Campaigns by Spend', height=280)
    st.altair_chart(chart, use_container_width=True)

# ── Row 4: TikTok Funnel + Google ROAS ───────────────────────────────────────
st.markdown('<div class="section-title">Platform-Specific Insights</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)

with c1:
    tt = fdf[fdf['platform'] == 'TikTok'].copy()
    funnel_vals = {
        '25% watched':  tt['video_watch_25'].sum(),
        '50% watched':  tt['video_watch_50'].sum(),
        '75% watched':  tt['video_watch_75'].sum(),
        '100% watched': tt['video_watch_100'].sum(),
    }
    total_vv_tt = tt['video_views'].sum()
    funnel = pd.DataFrame({
        'Stage': list(funnel_vals.keys()),
        'Rate':  [round(v / total_vv_tt * 100, 1) if total_vv_tt else 0 for v in funnel_vals.values()],
        'order': [4, 3, 2, 1]
    })
    bars = alt.Chart(funnel).mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6).encode(
        x=alt.X('Rate:Q', title='Completion Rate (%)'),
        y=alt.Y('Stage:N', sort=alt.SortField('order'), title=None),
        color=alt.Color('Rate:Q', scale=alt.Scale(scheme='blues'), legend=None),
        tooltip=['Stage:N', alt.Tooltip('Rate:Q', format='.1f', title='%')]
    ).properties(title='TikTok Video Completion Funnel (%)', height=240)
    labels = alt.Chart(funnel).mark_text(dx=18, color='#94a3b8', fontSize=11).encode(
        x='Rate:Q', y=alt.Y('Stage:N', sort=alt.SortField('order')),
        text=alt.Text('Rate:Q', format='.1f')
    )
    st.altair_chart(bars + labels, use_container_width=True)

with c2:
    g = fdf[fdf['platform'] == 'Google'].copy()
    g_roas = g.groupby('campaign_name').agg(
        spend=('spend', 'sum'), roas=('roas', 'mean'),
        conversions=('conversions', 'sum')
    ).reset_index().sort_values('roas', ascending=False)
    g_roas['roas'] = g_roas['roas'].round(2)
    bars = alt.Chart(g_roas).mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6).encode(
        x=alt.X('roas:Q', title='ROAS (x)'),
        y=alt.Y('campaign_name:N', sort='-x', title=None),
        color=alt.Color('roas:Q', scale=alt.Scale(scheme='blues'), legend=None),
        tooltip=['campaign_name:N', alt.Tooltip('roas:Q', format='.2f', title='ROAS'),
                 alt.Tooltip('spend:Q', format='$.0f')]
    ).properties(title='Google ROAS by Campaign', height=240)
    labels = alt.Chart(g_roas).mark_text(dx=18, color='#94a3b8', fontSize=11).encode(
        x='roas:Q', y=alt.Y('campaign_name:N', sort='-x'),
        text=alt.Text('roas:Q', format='.2f')
    )
    rule = alt.Chart(pd.DataFrame({'x': [1]})).mark_rule(
        color='#ef4444', strokeDash=[4, 4], strokeWidth=1.5
    ).encode(x='x:Q')
    st.altair_chart(bars + labels + rule, use_container_width=True)

# ── Row 5: Scatter + FB Spend vs CPA ─────────────────────────────────────────
st.markdown('<div class="section-title">Reach & Engagement Analysis</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)

with c1:
    scatter = fdf.groupby(['platform', 'campaign_name']).agg(
        impressions=('impressions', 'sum'),
        clicks=('clicks', 'sum'),
        spend=('spend', 'sum')
    ).reset_index()
    scatter['ctr'] = (scatter['clicks'] / scatter['impressions'] * 100).round(2)
    chart = alt.Chart(scatter).mark_circle().encode(
        x=alt.X('impressions:Q', title='Impressions'),
        y=alt.Y('clicks:Q', title='Clicks'),
        color=alt.Color('platform:N', scale=color_scale),
        size=alt.Size('spend:Q', scale=alt.Scale(range=[100, 1500]), legend=None),
        tooltip=['platform:N', 'campaign_name:N',
                 alt.Tooltip('impressions:Q', format=','),
                 alt.Tooltip('clicks:Q', format=','),
                 alt.Tooltip('ctr:Q', format='.2f', title='CTR %'),
                 alt.Tooltip('spend:Q', format='$.0f')]
    ).properties(title='Impressions vs Clicks (bubble = spend)', height=260).interactive()
    st.altair_chart(chart, use_container_width=True)

with c2:
    fb = fdf[fdf['platform'] == 'Facebook'].groupby('campaign_name').agg(
        spend=('spend', 'sum'), conversions=('conversions', 'sum')
    ).reset_index()
    fb['cpa'] = (fb['spend'] / fb['conversions']).round(2)
    base = alt.Chart(fb).encode(
        x=alt.X('campaign_name:N', title=None, axis=alt.Axis(labelAngle=-20))
    )
    bars = base.mark_bar(
        color='#1877f2', opacity=0.85,
        cornerRadiusTopLeft=4, cornerRadiusTopRight=4
    ).encode(
        y=alt.Y('spend:Q', title='Spend ($)'),
        tooltip=['campaign_name:N', alt.Tooltip('spend:Q', format='$.0f')]
    )
    line = base.mark_line(color='#f472b6', strokeWidth=2.5, point=True).encode(
        y=alt.Y('cpa:Q', title='CPA ($)', axis=alt.Axis(titleColor='#f472b6')),
        tooltip=['campaign_name:N', alt.Tooltip('cpa:Q', format='$.2f', title='CPA')]
    )
    chart = alt.layer(bars, line).resolve_scale(y='independent').properties(
        title='Facebook: Spend vs CPA by Campaign', height=260
    )
    st.altair_chart(chart, use_container_width=True)

# ── Key Insights ──────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Key Insights</div>', unsafe_allow_html=True)
best_cpa_p = pm.loc[pm['CPA ($)'].idxmin(), 'platform']
best_cpa_v = pm['CPA ($)'].min()
best_ctr_p = pm.loc[pm['CTR (%)'].idxmax(), 'platform']
best_ctr_v = pm['CTR (%)'].max()
top_roas   = g_roas.iloc[0]

st.markdown(f"""<div class="insight-box">
  <h4>📌 Automated Insights</h4>
  <ul>
    <li><b>{best_cpa_p}</b> has the lowest CPA at <b>${best_cpa_v:.2f}</b> — most cost-efficient platform for conversions</li>
    <li><b>{best_ctr_p}</b> leads on CTR at <b>{best_ctr_v:.2f}%</b> — audience most responsive to ad creative</li>
    <li>Google's <b>{top_roas['campaign_name']}</b> delivers the highest ROAS at <b>{top_roas['roas']}x</b> — strongest revenue return</li>
    <li>TikTok drives the highest impression volume — watch completion drops past 50%, consider shorter creatives</li>
    <li>Facebook Retargeting (Cart_Abandoners) shows the highest engagement rate — bottom-funnel audience responding well</li>
  </ul>
</div>""", unsafe_allow_html=True)

st.markdown("""<div style='text-align:center;color:#334155;font-size:11px;
     margin-top:32px;padding-top:16px;border-top:1px solid #1e293b;'>
  Cross-Channel Ads Dashboard · Source: ads_marketing_analytics.csv · January 2024
</div>""", unsafe_allow_html=True)
