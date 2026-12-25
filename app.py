import datetime
from database.db import add_bill, add_user, get_user_bills, init_db, verify_user
from modules.charts import create_bar_chart, create_pie_chart
from modules.numpy_logic import get_stats
from modules.pandas_logic import category_summary, store_summary
from modules.user_input import save_bill_to_csv
import streamlit as st

init_db()

st.set_page_config(
    page_title="Shopping Bill Analyzer",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Professional Custom CSS
st.markdown(
    """
    <style>
    .hero-title {
        font-size: 2.3rem;
        font-weight: 800;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .hero-sub {
        color: #4B5563;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    div[data-testid="stMetric"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        padding: 12px 16px;
        border-radius: 12px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] div {
        color: #F8FAFC !important;
    }
    </style>
""",
    unsafe_allow_html=True,
)

if "user_id" not in st.session_state:
  st.session_state.user_id = None
  st.session_state.username = None

# ==========================================
# SCREEN 1: LOGIN & SIGNUP (Direct Login on Signup)
# ==========================================
if st.session_state.user_id is None:
  _, col_center, _ = st.columns([1, 2, 1])
  with col_center:
    st.markdown(
        '<div class="hero-title">🛒 Shopping Bill Analyzer</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-sub">Your daily and monthly expenses..'
        "Smartly,Track and Analyze your bill</div>",
        unsafe_allow_html=True,
    )

    tab_login, tab_signup = st.tabs(["🔐 Login", "📝 Create Account"])

    with tab_login:
      with st.form("login_form"):
        l_user = st.text_input("Username")
        l_pass = st.text_input("Password", type="password")
        if st.form_submit_button("Login", use_container_width=True):
          uid = verify_user(l_user.strip(), l_pass)
          if uid:
            st.session_state.user_id = uid
            st.session_state.username = l_user.strip()
            st.rerun()
          else:
            st.error("Invalid Username or Password!!\nPlease check data again")

    with tab_signup:
      with st.form("signup_form"):
        s_user = st.text_input("Create a Username")
        s_pass = st.text_input("Create a  Password", type="password")
        if st.form_submit_button(
            "Sign Up & Continue", use_container_width=True
        ):
          if s_user.strip() and s_pass:
            if add_user(s_user.strip(), s_pass):
              uid = verify_user(s_user.strip(), s_pass)
              st.session_state.user_id = uid
              st.session_state.username = s_user.strip()
              st.rerun()
            else:
              st.error("This username is already exist")
          else:
            st.warning("Please fill both the details Username and Password")

# ==========================================
# SCREEN 2: MAIN PROFESSIONAL DASHBOARD
# ==========================================
else:
  st.sidebar.markdown(f"### 👤 {st.session_state.username}")
  st.sidebar.caption("Personal Expense Tracker")
  st.sidebar.divider()

  menu = st.sidebar.radio(
      "Menu",
      [
          "🏠 Home",
          "➕ Add New Bill",
          "🧾 My Bills & Reports",
          "📈 Visual Analytics",
      ],
  )

  st.sidebar.divider()
  if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state.user_id = None
    st.session_state.username = None
    st.rerun()

  df = get_user_bills(st.session_state.user_id)

  # ------------------------------------------
  # PAGE 1: HOME PAGE
  # ------------------------------------------
  if menu == "🏠 Home":
    st.markdown(
        '<div class="hero-title">Welcome back,'
        f" {st.session_state.username}! 👋</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
    '<div class="hero-sub">Your shopping expenses real-time dashboard overview.</div>',
    unsafe_allow_html=True,
)

    if df.empty:
      st.info(
          "There is no any bill added. Please click on left sidebar to **'➕ Add New Bill'**"
      )
    else:
      stats = get_stats(df)
      c1, c2, c3, c4 = st.columns(4)
      c1.metric("💰 Total expense", f"₹ {stats['total']:,.2f}")
      c2.metric("📊 Average Bill", f"₹ {stats['average']:,.2f}")
      c3.metric("⬆️ Highest Bill", f"₹ {stats['max']:,.2f}")
      c4.metric("🧾 Total Items", f"{len(df)}")

      st.divider()
      col_a, col_b = st.columns([3, 2])
      with col_a:
        st.subheader("🕒 Recent Transactions")
        st.dataframe(df.head(5), use_container_width=True, hide_index=True)
      with col_b:
        st.subheader("🏆 Category Breakdown")
        st.dataframe(category_summary(df), use_container_width=True)

  # ------------------------------------------
  # PAGE 2: ADD NEW BILL
  # ------------------------------------------
  elif menu == "➕ Add New Bill":
    st.markdown(
        '<div class="hero-title">➕ Add New Bill</div>', unsafe_allow_html=True
    )
    st.markdown(
        '<div class="hero-sub">Enter data safely, your data will store in sq3lite and csv'
        "</div>",
        unsafe_allow_html=True,
    )

    with st.form("bill_form", clear_on_submit=True):
      col1, col2 = st.columns(2)
      with col1:
        bill_date = st.date_input("📅 Date", datetime.date.today())
        item = st.text_input("🛍️ Item Name *")
        category = st.selectbox(
            "📂 Category",
            [
                "Groceries",
                "Electronics",
                "Clothing",
                "Snacks",
                "Travel",
                "Other",
            ],
        )
      with col2:
        store = st.text_input("🏪 Shop / Store Name (Optional)")
        qty = st.number_input("🔢 Quantity", min_value=1, value=1)
        unit_price = st.number_input(
            "💵 Unit Price (₹)", min_value=1.0, value=100.0
        )

      if st.form_submit_button("💾 Save Bill", use_container_width=True):
        if item.strip():
          Date_str = str(bill_date)
          Store_name = store.strip() if store.strip() else "Not Specified"
          add_bill(
              st.session_state.user_id,
              Date_str,
              Store_name,
              Item.strip(),
              Category,
              Qty,
              Unit_price,
          )
          save_bill_to_csv(
              Date_str, Store_name, Item.strip(), Category, Qty, Unit_price
          )
          st.success(f"'{Item.strip()}' Bill has been saved!!")
        else:
          st.warning("The item's name is neccessary")

  # ------------------------------------------
  # PAGE 3: MY BILLS, FILTERS & CSV DOWNLOAD
  # ------------------------------------------
  elif menu == "🧾 My Bills & Reports":
    st.markdown(
        '<div class="hero-title">🧾 My Bills & Reports</div>',
        unsafe_allow_html=True,
    )
    if df.empty:
      st.info("No bill found, firstly add items from add bills")
    else:
      # Search & Filter Controls
      f1, f2 = st.columns([2, 1])
      with f1:
        search_query = st.text_input("🔍 Search Item or Store")
      with f2:
        categories = ["All"] + sorted(df["category"].unique().tolist())
        selected_cat = st.selectbox("Filter by Category", categories)

      filtered_df = df.copy()
      if search_query.strip():
        q = search_query.strip().lower()
        filtered_df = filtered_df[
            filtered_df["item"].str.lower().str.contains(q)
            | filtered_df["store"].str.lower().str.contains(q)
        ]
      if selected_cat != "All":
        filtered_df = filtered_df[filtered_df["category"] == selected_cat]

      st.dataframe(filtered_df, use_container_width=True, hide_index=True)

      # Download CSV Button
      csv_data = filtered_df.to_csv(index=False).encode("utf-8")
      st.download_button(
          label="⬇️ Download Report (CSV)",
          data=csv_data,
          file_name=f"{st.session_state.username}_shopping_bills.csv",
          mime="text/csv",
      )

      st.divider()
      col_left, col_right = st.columns(2)
      with col_left:
        st.subheader("📂 Category-wise Summary")
        st.dataframe(category_summary(filtered_df), use_container_width=True)
      with col_right:
        st.subheader("🏪 Store-wise Summary")
        st.dataframe(store_summary(filtered_df), use_container_width=True)

  # ------------------------------------------
  # PAGE 4: VISUAL ANALYTICS
  # ------------------------------------------
  elif menu == "📈 Visual Analytics":
    st.markdown(
        '<div class="hero-title">📈 Visual Analytics</div>',
        unsafe_allow_html=True,
    )
    if df.empty:
      st.info("For looking chart minimum 1 bill needed")
    else:
      cat_data = category_summary(df)
      chart1, chart2 = st.columns(2)
      with chart1:
        st.subheader("Category Bar Chart")
        st.pyplot(create_bar_chart(cat_data))
      with chart2:
        st.subheader("Category Share (Pie Chart)")
        st.pyplot(create_pie_chart(cat_data))