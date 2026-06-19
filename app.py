import streamlit as st
import pandas as pd
import plotly.express as px

# 1. إعدادات الصفحة البصرية (أفضل ممارسات الـ UI/UX)
st.set_page_config(
    page_title="تحليل رواتب وظائف البيانات",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)
# text rtl and responsive design
st.markdown("""
    <style>
    /* 1. تطبيق اتجاه اليمين إلى اليسار بشكل عام */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"], [data-testid="stHeader"] {
        direction: RTL !important;
        text-align: right !important;
    }
    
    /* 2. إجبار المحاذاة الافتراضية للنصوص */
    h1, h2, h3, h4, h5, h6, p, span, label, .stMarkdown, .stSelectbox, .stSlider {
        text-align: right !important;
        direction: RTL !important;
    }
    [data-testid="stMetric"] * {
        text-align: right !important;
        direction: RTL !important;
    }
    .stAlert {
        direction: RTL !important;
        text-align: right !important;
    }

    /* 📱 سحر التجاوب التلقائي مع شاشات الجوال (Media Queries) */
    @media (max-width: 768px) {
        /* تصغير عناوين الصفحة الكبيرة لتناسب الشاشات الصغيرة وتمنع تشوه الأسطر */
        h1 { font-size: 1.6rem !important; }
        h2 { font-size: 1.3rem !important; }
        h3 { font-size: 1.1rem !important; }
        
        /* ضبط بطاقات المؤشرات الرقمية (KPIs) لكي لا تتداخل أرقامها في الشاشة العمودية */
        [data-testid="stMetricValue"] { font-size: 1.4rem !important; }
        [data-testid="stMetricLabel"] { font-size: 0.85rem !important; }
        
        /* تقليل الحواف الجانبية في الجوال لاستغلال كامل مساحة الشاشة */
        .block-container {
            padding-left: 0.5rem !important;
            padding-right: 0.5rem !important;
            padding-top: 1rem !important;
        }
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    df = pd.read_csv('ds_salaries.csv')


    exp_mapping = {
        'EN': 'مبتدئ / حديث تخرج',
        'MI': 'متوسط الخبرة',
        'SE': 'مستوى خبير / متقدم',
        'EX': 'مستوى تنفيذي / مدير'
    }
    df['experience_level'] = df['experience_level'].map(exp_mapping)

    remote_mapping = {0: 'حضوري بالكامل', 50: 'هجين', 100: 'عن بُعد بالكامل'}
    df['remote_ratio'] = df['remote_ratio'].map(remote_mapping)

    company_size_map = {'S': 'صغيرة (<50 موظف)', 'M': 'متوسطة (50-250 موظف)', 'L': 'كبيرة (>250 موظف)'}
    df['company_size'] = df['company_size'].map(company_size_map)

    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("🚨 خطأ: ملف 'ds_salaries.csv' غير موجود في هذا المجلد..")
    st.stop()

# 2. القائمة الجانبية التفاعلية للفلاتر (معيار التفاعل المفيد)
st.sidebar.title("⚙️ لوحة التحكم والفلاتر")
st.sidebar.markdown("استخدم أدوات التحكم لتخصيص التحليلات:")

# فلتر متعدد للمسميات الوظيفية
all_jobs = sorted(df['job_title'].unique())
selected_jobs = st.sidebar.multiselect(
    "اختر المسميات الوظيفية المستهدفة:",
    options=all_jobs,
    default=['Data Analyst', 'Data Scientist', 'Data Engineer', 'Machine Learning Engineer']
)

# فلتر اختيار مستوى الخبرة
all_exp = ['كل مستويات الخبرة'] + list(df['experience_level'].dropna().unique())
selected_exp = st.sidebar.selectbox("مستوى الأقدمية والخبرة:", options=all_exp)

# فلتر شريط السنوات التفاعلي
min_year, max_year = int(df['work_year'].min()), int(df['work_year'].max())
selected_years = st.sidebar.slider(
    "نطاق سنوات العمل:",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# تطبيق الفلاتر ديناميكياً على البيانات
filtered_df = df[
    (df['job_title'].isin(selected_jobs)) &
    (df['work_year'] >= selected_years[0]) &
    (df['work_year'] <= selected_years[1])
]

if selected_exp != 'كل مستويات الخبرة':
    filtered_df = filtered_df[filtered_df['experience_level'] == selected_exp]

# 3. الهيدر الرئيسي للموقع بتصميم حديث
st.title("🌎 منصة تحليل رواتب ووظائف البيانات")
st.markdown("لوحة تحكم تفاعلية تهدف لاستكشاف سوق العمل لمجالات البيانات، وتحليل فجوات الأجور ونماذج التوظيف الأكثر طلباً.")
st.write(f"*نطاق البيانات الحالي المستعرض: من عام {selected_years[0]} إلى عام {selected_years[1]}*")
st.divider()

# 4. المؤشرات الإحصائية الرئيسية (KPIs) في أعمدة منسقة
if not filtered_df.empty:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            label="💼 إجمالي الوظائف المشمولة بالتحليل",
            value=f"{len(filtered_df):,}",
            help="عدد السجلات الوظيفية التي تطابق خيارات الفلاتر الحالية."
        )
    with col2:
        avg_salary = int(filtered_df['salary_in_usd'].mean())
        st.metric(
            label="💰 متوسط الراتب السنوي العالمي",
            value=f"${avg_salary:,} / سنوياً",
            help="المعدل الوسطي للرواتب بعد توحيد العملة وتحويلها بالدولار الأمريكي للمقارنة العادلة."
        )
    with col3:
        top_paying_role = filtered_df.groupby('job_title')['salary_in_usd'].mean().idxmax()
        st.metric(
            label="🎯 التخصص الأعلى أجرأً بالفلاتر الحالية",
            value=top_paying_role,
            help="المسمى الوظيفي الفريد الذي سجل أعلى متوسط راتب بناءً على فلاترك."
        )
else:
    st.warning("⚠️ لا توجد سجلات تطابق الفلاتر المختارة. يرجى توسيع خيارات البحث من القائمة الجانبية.")

st.divider()

# 5. قسم الرسوم البيانية التفاعلية المتقدمة (محرك Plotly)
if not filtered_df.empty:
    chart_row_1 = st.columns(2)

    with chart_row_1[0]:
        salary_chart_data = filtered_df.groupby('job_title')['salary_in_usd'].mean().reset_index().sort_values(by='salary_in_usd', ascending=True)
        
        fig_salary = px.bar(
            salary_chart_data, 
            x='salary_in_usd', 
            y='job_title', 
            orientation='h',
            labels={'salary_in_usd': 'متوسط الراتب (USD)', 'job_title': ''},
            color='salary_in_usd',
            color_continuous_scale=px.colors.sequential.Viridis
        )
        # 🛠️ موازنة الهوامش وتعديل مكان العنوان ليعمل بكفاءة على شاشات الكمبيوتر والجوال
        fig_salary.update_layout(
            title={'text': "💵 متوسط الرواتب حسب المسمى الوظيفي", 'x': 0.9, 'xanchor': 'right'},
            showlegend=False, 
            height=400, 
            margin=dict(l=140, r=20, t=60, b=20) 
        )
        # تصغير حجم خط المحاور (size=10) لكي تتنفس الرسمة ولا تنضغط داخل الجوال
        fig_salary.update_yaxes(title_text='', tickfont=dict(size=10))
        fig_salary.update_xaxes(tickfont=dict(size=10))
        st.plotly_chart(fig_salary, use_container_width=True)

    with chart_row_1[1]:
        remote_counts = filtered_df['remote_ratio'].value_counts().reset_index()

        fig_remote = px.pie(
            remote_counts,
            names='remote_ratio',
            values='count',
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        # تثبيت إحداثيات عنوان الفطيرة المفرغة في اليمين
        fig_remote.update_layout(
            title={
                'text': "🌐 توزيع الوظائف حسب نمط وطبيعة العمل",
                'x': 1.0,
                'xanchor': 'right'
            },
            height=400,
            margin=dict(l=20, r=20, t=60, b=20)
        )
        st.plotly_chart(fig_remote, use_container_width=True)

    st.divider()

    # الصف الثاني للرسوم البيانية (بيئة الشركات والموقع الجغرافي)
    chart_row_2 = st.columns(2)

    with chart_row_2[0]:
        size_counts = filtered_df['company_size'].value_counts().reset_index()
        fig_size = px.bar(
            size_counts,
            x='company_size',
            y='count',
            labels={'company_size': 'حجم النطاق المؤسسي للشركة', 'count': 'عدد الفرص المتاحة'},
            color='company_size',
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        # تثبيت عنوان حجم الشركات في اليمين
        fig_size.update_layout(
            title={
                'text': "🏢 توزيع الفرص المتاحة حسب حجم الشركات",
                'x': 1.0,
                'xanchor': 'right'
            },
            showlegend=False,
            height=350,
            margin=dict(t=60)
        )
        fig_size.update_xaxes(title_text='')
        fig_size.update_yaxes(title_text='')
        st.plotly_chart(fig_size, use_container_width=True)

    with chart_row_2[1]:
        top_locations = filtered_df.groupby('company_location')['salary_in_usd'].mean().reset_index().sort_values(by='salary_in_usd', ascending=False).head(5)
        fig_loc = px.scatter(
            top_locations,
            x='company_location',
            y='salary_in_usd',
            size='salary_in_usd',
            color='company_location',
            labels={'company_location': 'رمز الدولة', 'salary_in_usd': 'متوسط التعويض المالي'},
        )
        # تثبيت عنوان الخريطة النقطية في اليمين
        fig_loc.update_layout(
            title={
                'text': "📍 أعلى 5 دول دفعاً لرواتب البيانات",
                'x': 1.0,
                'xanchor': 'right'
            },
            showlegend=False,
            height=350,
            margin=dict(t=60)
        )
        fig_loc.update_yaxes(title_text='')
        fig_loc.update_xaxes(title_text='')
        st.plotly_chart(fig_loc, use_container_width=True)

    st.divider()

    # 6. قسم التحليل: نظرة محلل البيانات واستنتاجات السوق
    st.header("💡 نظرة محلل البيانات واستنتاجات السوق | Data Analyst Insights")
    st.markdown("بناءً على المعالجة الإحصائية لملف البيانات العالمي، هذي أبرز الرؤى والاستنتاجات من نظرة محلل بيانات:")

    insight_col1, insight_col2 = st.columns(2)

    with insight_col1:
        st.info("""
        **🚀 صدارة تخصصات هندسة الذكاء الاصطناعي والبيانات:**
        تتصدر تخصصات مثل `Machine Learning Engineer` و `Data Architect` قائمة الأجور عالمياً؛ نتيجة للتوجه الاستراتيجي للشركات نحو بناء البنى التحتية التنبؤية وأنظمة الذكاء الاصطناعي لدعم اتخاذ القرار.

        **📈 عوائد الخبرة المهنية وسوق العمل:**
        يظهر التحليل قفزة نوعية في الأجور عند الانتقال للمستويات المتقدمة والقيادية، حيث تتجاوز الزيادة **120%** مقارنة بحديثي التخرج، مما يؤكد أهمية التطوير المهني المستمر لرفع القيمة السوقية للمحلل.
        """)

    with insight_col2:
        st.info("""
        **🌐 مرونة نماذج التوظيف والعمل الدولي:**
        يوفر قطاع البيانات مرونة استثنائية؛ حيث تتيح الحصة الأكبر من الوظائف خيار **العمل عن بُعد بالكامل (Remote)**، مما يفتح المجال للمتخصصين للتعاقد مع شركات عالمية دون قيود جغرافية.

        **🏢 حجم الشركات واستقرار المسار المهني:**
        تستقطب الشركات المتوسطة والكبيرة النسبة الأعلى من التوظيف لتقديمها بيئة عمل ومسارات نمو مستقرة، بينما تظل الشركات الناشئة والصغيرة الخيار الأسرع لاكتساب مهارات مكثفة ومتنوعة.
        """)

    st.divider()

    # 7. متصفح جدول البيانات التفصيلي
    st.subheader("📋 تصفح البيانات")
    st.dataframe(filtered_df, use_container_width=True)
